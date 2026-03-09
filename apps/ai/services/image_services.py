from functools import partial
import json
import os
from queue import Queue
import random
import threading
from typing import Callable, Optional

from apps.ai.api.dtos.generate_image_dto import *  # noqa: F403
from apps.ai.api.dtos.request_data_dto import RequestDataDto
from apps.ai.constants.enums import AIJobEvent, AIJobEventStatus, ImageProvider, WebhookEvent
from apps.ai.instance import OpenAIInstance
from apps.ai.prompts.prompt_utils_images import PromptUtilsImages
from apps.ai.services.ai_job_response_services import AiJobResponseServices
from apps.ai.api.ai_services.ai_management_services import AiManagementServices
from apps.ai.services.deep_ai_img_services import DeepAiImgServices
from apps.ai.services.getimg_services import GetimgServices
from apps.ai.services.modellab_image_services import ModellabImageServices
from apps.ai.services.webhook_services import WebhookServices
from apps.ai.utils.debug_utils import DebugUtils
from apps.ai.utils.exception_utils import ExceptionUtils


class ImageServices:
    ACTIVITY_IMAGE = "ACTIVITY_IMAGE"
    DIALOG_IMAGE = "DIALOG_IMAGE"
    uuid_queue: Queue
    chat_service = AiManagementServices()
    getimg_service = GetimgServices()
    modellab_service = ModellabImageServices()
    deepai_service = DeepAiImgServices()

    def __init__(self):
        self.openai = OpenAIInstance.instance().get_openai()
        self.uuid_queue = Queue()
        self.generated_images = []

    def generate_vocab_prompt(self, request_dto: RequestDataDto):
        word = request_dto.ai_task_inputs.get("prompt")
        intermediate_prompt = PromptUtilsImages.prompt_generate_vocab_image(request_dto)

        image_prompt = self.chat_service.single_exchange(
            intermediate_prompt, "You are a prompt engineer for FLUX image generation models"
        )
        DebugUtils.log_on_demand(
            "generate_vocab_prompt image_prompt",
            f"{word} \n\n{intermediate_prompt}\n\n {image_prompt}",
            None,
            toggle=False,
        )

        return image_prompt

    def generate_dialog_prompt(self, request_dto: RequestDataDto):
        intermediate_prompt = PromptUtilsImages.prompt_generate_dialog_image(request_dto)
        image_prompt = self.chat_service.single_exchange(
            intermediate_prompt, "You are a prompt engineer for FLUX image generation models"
        )
        return image_prompt

    def generate_generic_prompt(self, request_dto: RequestDataDto):
        intermediate_prompt = PromptUtilsImages.prompt_generate_image(request_dto)
        image_prompt = self.chat_service.single_exchange(
            intermediate_prompt, "You are a prompt engineer for FLUX image generation models"
        )
        return image_prompt

    def response_running_status_to_webhook(
        self,
        request_dto: RequestDataDto,
        event: WebhookEvent = WebhookEvent.DIALOG_IMAGE_GENERATED,
        webhook_url=None,
    ):
        WebhookServices.send_running_status_response_to_course_webhook(
            request_dto, type=event, webhook_url=webhook_url
        )
        self.uuid_queue.put(request_dto.assistant_data["currentUuid"])

    def handle_generating_images(
        self, request_dto: RequestDataDto, provider: ImageProvider, retry_callback=None
    ):
        DebugUtils.logger.info(f"handle_generating_images: {provider.value}")
        image_count = request_dto.ai_task_inputs.get("imageCount") or 1
        queue = Queue()
        response = {}
        BE_host = os.getenv("URL_BE_NESTJS")
        webhook_url = f"{BE_host}/ai-job/webhook"

        if request_dto.ai_task_inputs.get("mediaTask") == self.ACTIVITY_IMAGE:
            request_dto.ai_task_inputs["prompt"] = self.generate_vocab_prompt(request_dto)
        elif request_dto.ai_task_inputs.get("mediaTask") == self.DIALOG_IMAGE:
            request_dto.ai_task_inputs["prompt"] = self.generate_dialog_prompt(request_dto)
        else:
            request_dto.ai_task_inputs["prompt"] = self.generate_generic_prompt(request_dto)
        DebugUtils.log_on_demand(
            "handle_generating_images", request_dto.ai_task_inputs, toggle=False
        )

        try:
            # self.response_running_status_to_webhook(request_dto = request_dto, event = WebhookEvent.IMAGE_GENERATED, webhook_url = webhook_url)
            request_dto.event_history[AIJobEvent.AI_SEND_TO_CLOUD_SERVICE.value] = (
                AIJobEventStatus.COMPLETE.value
            )

            # Start worker threads
            for _ in range(image_count):
                t = threading.Thread(
                    target=self.worker,
                    kwargs={
                        "q": queue,
                        "callback": partial(
                            self.response_generated_images_result_to_webhook,
                            request_dto=request_dto,
                            provider=provider,
                        ),
                    },
                )
                t.daemon = (
                    True  # Mark the thread as a daemon so it exits when the main thread exits
                )
                t.start()

            # Put GenerateImageDto objects into the queue
            for index in range(image_count):
                new_image_dto = GenerateImageDto(**request_dto.ai_task_inputs)
                new_image_dto.index = index
                queue.put(new_image_dto)

            # Block until all tasks are done
            queue.join()
            request_dto.event_history[AIJobEvent.AI_RECEIVE_FROM_CLOUD_SERVICE.value] = (
                AIJobEventStatus.COMPLETE.value
            )

            # Stop workers by sending None to the queue
            for _ in range(image_count):
                queue.put(None)

            if len(self.generated_images) == 0:
                raise Exception("No image generated")
            DebugUtils.event_history(request_dto, "handle_generating_images success", toggle=False)

            response = AiJobResponseServices.generate_completed_response(
                request_dto=request_dto,
                type=WebhookEvent.IMAGE_GENERATED,
                data={"images": self.generated_images},
            )
        except Exception as e:
            ExceptionUtils.log_exception(e)
            if retry_callback:
                DebugUtils.logger.warning(
                    f"handle_generating_images retry_callback {str(e)} {request_dto.metadata.get('taskId', '')}"
                )
                retry_callback(request_dto)
                return
            request_dto.event_history[AIJobEvent.SEND_TO_BE.value] = AIJobEventStatus.FAILED.value
            response = AiJobResponseServices.generate_failed_response(
                request_dto, type=WebhookEvent.IMAGE_GENERATED, errorMessage=str(e)
            )

        request_dto.event_history[AIJobEvent.SEND_TO_BE.value] = AIJobEventStatus.COMPLETE.value

        WebhookServices.send_data_to_webhook(
            request_dto=response, webhook_url=webhook_url, label="generating images"
        )

    def response_generated_images_result_to_webhook(
        self, dto: GenerateImageDto, request_dto: RequestDataDto, provider: ImageProvider
    ):
        DebugUtils.log_on_demand(
            "response_generated_images_result_to_webhook", dto, None, toggle=False
        )
        image_count = dto.imageCount or 1
        try:
            _generated_image = self._generate_image_for_webhook_response(
                dto=dto, provider=provider, image_index=dto.index + 1, total=image_count
            )
            self.generated_images.append(_generated_image)
        except Exception as e:
            request_dto.event_history[AIJobEvent.AI_RECEIVE_FROM_CLOUD_SERVICE.value] = (
                AIJobEventStatus.FAILED.value
            )

            ExceptionUtils.log_exception(e)
            DebugUtils.logger.error(f"error when generating image: {e}")
            # Send failed status to webhook
            BE_host = os.getenv("URL_BE_NESTJS")
            webhook_url = f"{BE_host}/ai-job/webhook"

            failed_response = AiJobResponseServices.generate_failed_response(
                request_dto, type=WebhookEvent.IMAGE_GENERATED, errorMessage=str(e)
            )
            WebhookServices.send_data_to_webhook(
                request_dto=failed_response,
                webhook_url=webhook_url,
                label="generating image failed",
            )

    def worker(self, q: Queue, callback: Optional[Callable] = None):
        while True:
            dto = q.get()  # Get a GenerateImageDto object from the queue
            if dto is None:
                break  # Break the loop if None is received

            if callback is not None:
                callback(dto=dto)  # Pass the dto explicitly

            q.task_done()  # Notify the queue that the task is complete

    def _generate_image_for_webhook_response(
        self, dto: GenerateImageDto, provider: ImageProvider, image_index: int, total: int
    ):
        DebugUtils.logger.info(
            f"generate_image_for_webhook_response: {provider.value} {image_index} {total}"
        )
        _generated_image = self.generate_image(dto=dto, provider=provider)
        _generated_data = {}

        if _generated_image is list or len(_generated_image) > 0:
            _generated_data = {"image_url": _generated_image[0]}
        else:
            _generated_data = {
                "image_url": None,
            }

        _generated_data = {**_generated_data, "index": image_index, "total": total}

        return _generated_data

    def generate_flux_image(self, dto: GenerateImageDto):
        try:
            result = self.getimg_service.get_flux1_image(dto)

            DebugUtils.log_on_demand("generate_flux_image", result, None, toggle=False)

            if not "20" in str(result):
                raise Exception("generate_flux_image No Image retrieved", result)

            json_result = json.loads(result.text)

            return [json_result.get("url")]
        except Exception as e:
            ExceptionUtils.log_error_message(f"generate_flux_image {dto}")
            ExceptionUtils.log_exception(e)
            raise e

    def generate_stable_diffusion_image(self, dto: GenerateImageDto):
        try:
            DebugUtils.log_on_demand("generate_stable_diffusion_image", dto, None, toggle=False)
            result = self.getimg_service.get_stable_diffusion_v2_image(dto)

            DebugUtils.log_on_demand("generate_stable_diffusion_image", result, None, toggle=False)

            if not "20" in str(result):
                ExceptionUtils.log_error_message("!!failed!! generate_stable_diffusion_image")
                raise Exception("generate_stable_diffusion_imageNo Image retrieved", result)

            json_result = json.loads(result.text)

            return [json_result.get("url")]
        except Exception as e:
            ExceptionUtils.log_error_message(f"generate_stable_diffusion_image {dto.prompt}")
            ExceptionUtils.log_exception(e)
            raise e

    def generate_modellab_image(self, dto: GenerateImageDto):
        try:
            DebugUtils.log_on_demand("generate_modellab_image", dto, None, toggle=False)
            result = self.modellab_service.get_model_labs(dto)

            DebugUtils.log_on_demand("generate_modellab_image", result, None, toggle=False)

            if not "20" in str(result):
                ExceptionUtils.log_error_message("!!failed!! generate_modellab_image")
                raise Exception(f"generate_modellab_image No Image retrieved {str(result)}")

            json_result = json.loads(result.text)
            if json_result.get("status") == "error":
                raise Exception(f"generate_modellab_image No Image retrieved {result.text}")

            return [json_result.get("output")]
        except Exception as e:
            ExceptionUtils.log_error_message(f"generate_modellab_image {dto.prompt}")
            ExceptionUtils.log_exception(e)
            raise e

    def generate_deepai_image(self, dto: GenerateImageDto):
        try:
            DebugUtils.log_on_demand("generate_deepai_image", dto, None, toggle=False)
            result = self.deepai_service.get_text2img_image(dto)
            return [result[0]]
        except Exception as e:
            ExceptionUtils.log_error_message(f"generate_deepai_image {dto.prompt}")
            ExceptionUtils.log_exception(e)
            raise e

    def generate_dalle_image(self, dto: GenerateImageDto) -> list:
        try:
            DebugUtils.log_on_demand("generate_dalle_image", dto, None, toggle=False)

            size = dto.size.value
            n = dto.imageCount

            if dto.model == AiImageModel.V3:
                size = ImageSize.LARGE.value
                n = 1

            images = self.openai.images.generate(
                prompt=dto.prompt,
                model=dto.model.value,
                size=size,
                n=n,
            )

            DebugUtils.log_on_demand("generate_dalle_image", images, None, toggle=False)

            if images is not None:
                urls = list(map(lambda image: image.url, images.data))
                return urls

        except Exception as e:
            ExceptionUtils.log_error_message(f"generate_dalle_image {e}")
            raise e

    def generate_image(self, dto: GenerateImageDto, provider: ImageProvider, attempt=0) -> list:
        try:
            DebugUtils.log_on_demand("generate_image: attempt", attempt, None, toggle=True)
            DebugUtils.log_on_demand("generate_image: prompt", dto.prompt, None, toggle=False)
            if provider == ImageProvider.DALLE:
                return self.generate_dalle_image(dto)
            elif provider == ImageProvider.STABLE_DIFFUSION:
                return self.generate_stable_diffusion_image(dto)
            elif provider == ImageProvider.DEEPAI:
                return self.generate_deepai_image(dto)
        except Exception as e:
            ExceptionUtils.log_exception(e)
            # Randomly choose between models
            DebugUtils.logger.warning(f"generate_image failed {provider.value} {attempt}")
            attempt += 1
            if attempt > 3:
                raise Exception(f"generate_image failed {dto.prompt} {provider.value}")
            new_provider = random.choice([
                ImageProvider.STABLE_DIFFUSION,
                ImageProvider.MODELLAB,
                ImageProvider.DALLE,
                ImageProvider.DEEPAI,
            ])
            return self.generate_image(dto, new_provider, attempt)
