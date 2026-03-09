from enum import Enum

from apps.ai.api.dtos.base_dto import BaseDto

class PollyVoiceEngine(Enum):
    STANDARD = 'standard'
    NEURAL = 'neural'
    LONG_FORM = 'long-form'

class PollyVoiceOption(Enum):
    ALLOY = 'alloy'
    ECHO = 'echo'
    FABLE = 'fable'
    ONYX = 'onyx'
    NOVA = 'nova'
    SHIMMER = 'shimmer'
    
class PollyVoiceOutputFormat(Enum):
    JSON = 'json'
    MP3 = 'mp3'
    OGG_VORBIS = 'ogg_vorbis'
    PCM = 'pcm'
    
class PollyVoiceSampleRate(Enum):
    SAMPLE_RATE_8000 = '8000'
    SAMPLE_RATE_16000 = '16000'
    SAMPLE_RATE_22050 = '22050'
    SAMPLE_RATE_24000 = '24000'
    
class PollyTextType(Enum):
    SSML = 'ssml'
    TEXT = 'text'
    
from enum import Enum

class PollyVoiceId(Enum):
    ADITI = 'Aditi'
    ADRIANO = 'Adriano'
    AMY = 'Amy'
    ANDRES = 'Andres'
    ARIA = 'Aria'
    ARLET = 'Arlet'
    ARTHUR = 'Arthur'
    AYANDA = 'Ayanda'
    BIANCA = 'Bianca'
    BRIAN = 'Brian'
    CAMILA = 'Camila'
    CARLA = 'Carla'
    CARMEN = 'Carmen'
    CELINE = 'Celine'
    CHANTAL = 'Chantal'
    CONCHITA = 'Conchita'
    CRISTIANO = 'Cristiano'
    DANIEL = 'Daniel'
    DANIELLE = 'Danielle'
    DORA = 'Dora'
    ELIN = 'Elin'
    EMMA = 'Emma'
    ENRIQUE = 'Enrique'
    EWA = 'Ewa'
    FILIZ = 'Filiz'
    GABRIELLE = 'Gabrielle'
    GERAINT = 'Geraint'
    GIORGIO = 'Giorgio'
    GREGORY = 'Gregory'
    GWYNETH = 'Gwyneth'
    HALA = 'Hala'
    HANNAH = 'Hannah'
    HANS = 'Hans'
    HIUJIN = 'Hiujin'
    IDA = 'Ida'
    INES = 'Ines'
    ISABELLE = 'Isabelle'
    IVY = 'Ivy'
    JACEK = 'Jacek'
    JAN = 'Jan'
    JOANNA = 'Joanna'
    JOEY = 'Joey'
    JUSTIN = 'Justin'
    KAJAL = 'Kajal'
    KARL = 'Karl'
    KAZUHA = 'Kazuha'
    KENDRA = 'Kendra'
    KIMBERLY = 'Kimberly'
    LARA = 'Laura'
    LEA = 'Lea'
    LIAM = 'Liam'
    LISA = 'Lisa'
    LIV = 'Liv'
    LOTTE = 'Lotte'
    LUCIA = 'Lucia'
    LUPE = 'Lupe'
    MADS = 'Mads'
    MAJA = 'Maja'
    MARLENE = 'Marlene'
    MATHIEU = 'Mathieu'
    MATTHEW = 'Matthew'
    MAXIM = 'Maxim'
    MIA = 'Mia'
    MIGUEL = 'Miguel'
    MIZUKI = 'Mizuki'
    NAJA = 'Naja'
    NIAMH = 'Niamh'
    NICOLE = 'Nicole'
    OLA = 'Ola'
    OLIVIA = 'Olivia'
    PEDRO = 'Pedro'
    PENELOPE = 'Penelope'
    RAVEENA = 'Raveena'
    REMI = 'Remi'
    RICARDO = 'Ricardo'
    RUBEN = 'Ruben'
    RUSSELL = 'Russell'
    RUTH = 'Ruth'
    SALLI = 'Salli'
    SERGIO = 'Sergio'
    SEOYEON = 'Seoyeon'
    SOFIE = 'Sofie'
    STEPHEN = 'Stephen'
    SUVI = 'Suvi'
    TAKUMI = 'Takumi'
    TATYANA = 'Tatyana'
    THIAGO = 'Thiago'
    TOMOKO = 'Tomoko'
    VICKI = 'Vicki'
    VITORIA = 'Vitoria'
    ZAYD = 'Zayd'
    ZEINA = 'Zeina'
    ZHIYU = 'Zhiyu'

class PollyVoiceVolume(Enum):
    DEFAULT = 'default'
    SILENT = 'silent'
    X_SOFT = 'x-soft'
    SOFT = 'soft'
    MEDIUM = 'medium'
    LOUD = 'loud'
    X_LOUD = 'x-loud'
        
class PollyGenerateVoiceDto(BaseDto):
    def __init__(self, 

            engine: PollyVoiceEngine = PollyVoiceEngine.STANDARD,
            output_format: PollyVoiceOutputFormat = PollyVoiceOutputFormat.MP3,
            sample_rate: PollyVoiceSampleRate = PollyVoiceSampleRate.SAMPLE_RATE_24000,
            text_type: PollyTextType = PollyTextType.SSML,
            volume: PollyVoiceVolume = PollyVoiceVolume.DEFAULT,
            speed_rate: int = 100,
        ):
        

        self.engine = engine
        self.output_format = output_format
        self.sample_rate = sample_rate
        self.text_type = text_type
        self.volume = volume
        self.speed_rate = speed_rate
    
    def __toDict__(self):
        return {
            "engine": self.engine.value,
            "output_format": self.output_format.value,
            "sample_rate": self.sample_rate.value,
            "text_type": self.text_type.value,
            "volume": self.volume.value,
            "speed_rate": self.speed_rate,
        }


