import grpc
from concurrent import futures
from django.conf import settings
from openai import OpenAI

from apps.ai.utils.debug_utils import DebugUtils
from .proto import ai_service_pb2_grpc, ai_service_pb2
from apps.ai.api.dtos.request_data_dto import RequestDataDto
import tempfile
import traceback


class ImmyTalkServicer(ai_service_pb2_grpc.ImmyTalkServicer):

    def SendAudio(self, request, context):
        try:
            request_data_dto = RequestDataDto.from_proto(request)

            audio_data = request_data_dto.protobuf_binary_data
            if not audio_data:
                context.set_details("No audio data found in protobuf_binary_data.")
                context.set_code(grpc.StatusCode.INVALID_ARGUMENT)
                request_data_dto.status = 'error'
                request_data_dto.error = "Invalid audio data."
                request_data_dto.protobuf_binary_data = None  # Remove binary data
                response = request_data_dto.to_proto()
                return response

            transcript = self.process_audio_message(audio_data)

            if request_data_dto.data is None:
                request_data_dto.data = {}
            request_data_dto.data['transcript'] = transcript
            request_data_dto.status = 'completed'
            request_data_dto.type = 'immy.transcription'
            request_data_dto.protobuf_binary_data = None 

            response = request_data_dto.to_proto()
            return response

        except Exception as e:
            traceback.print_exc()
            context.set_details(f"Error during transcription: {e}")
            context.set_code(grpc.StatusCode.INTERNAL)
            request_data_dto.status = 'error'
            request_data_dto.error = str(e)
            request_data_dto.protobuf_binary_data = None  # Remove binary data
            response = request_data_dto.to_proto()
            return response


    def process_audio_message(self, audio_data):


        # Write audio data to a temporary file with the correct extension
        with tempfile.NamedTemporaryFile(suffix=".mp3") as temp_audio_file:
            temp_audio_file.write(audio_data)
            temp_audio_file.flush()

            client = OpenAI(api_key=settings.OPENAI_API_KEY)
            try:
                # Open the temporary audio file for reading in binary mode
                with open(temp_audio_file.name, "rb") as audio_file:
                    transcription = client.audio.transcriptions.create(
                        model="whisper-1",
                        file=audio_file,
                        response_format="text"
                    )
                return transcription
            except Exception as e:
                DebugUtils.logger.error(f"Error during transcription: {e}")
                traceback.print_exc()
                raise  # Re-raise the exception to be caught in SendAudio

def serve():
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    # Replace the method call with the correct one
    ai_service_pb2_grpc.add_ImmyTalkServicerServicer_to_server(
        ImmyTalkServicer(), server
    )

    # Listening on the specified port
    server.add_insecure_port("[::]:50051")  # Matches what the NestJS client is targeting
    server.start()
    try:
        server.wait_for_termination()  # Blocks until server is stopped
    except KeyboardInterrupt:
        server.stop(0)
        print("gRPC server stopped")