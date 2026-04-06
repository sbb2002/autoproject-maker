훌륭한 설계안입니다! 제시된 개념적 설계와 MVP 기준에 맞춰 MoodTune 파이썬 CLI 애플리케이션의 작동하는 코드를 작성해 보겠습니다.

---

### MoodTune Python CLI 앱 코드

본 코드는 다음을 포함합니다:

1.  **`songs.json` 파일:** 음악 데이터베이스 역할을 할 JSON 파일.
2.  **주요 Python 모듈:**
    *   `MoodTuneApp`: 전체 애플리케이션 흐름 제어.
    *   `MoodAnalyzer`: 사용자 기분 입력 처리 및 표준화.
    *   `MusicDatabase`: `songs.json` 로드 및 음악 검색.
    *   `RecommendationEngine`: 기분 기반 음악 추천 로직.
    *   `MusicPlayer`: 음악 정보 출력, 로컬 재생 (`playsound`), YouTube 링크 열기 (`webbrowser`).
3.  **설치 안내:** 필요한 라이브러리 설치 방법.
4.  **사용 방법:** 앱 실행 및 상호작용 방법.

---

#### 1. `songs.json` 파일 생성

프로젝트 루트 디렉토리에 `songs.json` 파일을 생성하고 다음 내용을 붙여넣으세요.
(로컬 MP3 파일 경로는 예시이며, 실제 파일이 없어도 앱은 작동하지만 로컬 재생은 되지 않습니다. `music` 폴더를 만들고 실제 MP3 파일을 넣어보실 수 있습니다.)

```json
[
    {
        "id": "1001",
        "title": "Sunshine Serenade",
        "artist": "Happy Tunes",
        "genre": ["Pop", "Acoustic"],
        "mood_tags": ["HAPPY", "CALM", "UPBEAT"],
        "file_path": "./music/sunshine_serenade.mp3",
        "youtube_link": "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
        "description": "밝고 따뜻한 햇살 같은 음악으로 하루를 시작해보세요."
    },
    {
        "id": "1002",
        "title": "Rainy Day Blues",
        "artist": "Melancholy Melody",
        "genre": ["Ballad", "Blues"],
        "mood_tags": ["SAD", "CALM", "MELANCHOLY"],
        "file_path": "./music/rainy_day_blues.mp3",
        "youtube_link": "https://www.youtube.com/watch?v=moSFLNqU4f0",
        "description": "비 오는 날, 따뜻한 차 한 잔과 함께 듣기 좋은 감성 발라드."
    },
    {
        "id": "1003",
        "title": "Adrenaline Rush",
        "artist": "Power Beats",
        "genre": ["Electronic", "Dance"],
        "mood_tags": ["ENERGIZED", "HAPPY", "UPBEAT"],
        "file_path": "./music/adrenaline_rush.mp3",
        "youtube_link": "https://www.youtube.com/watch?v=ZXy1qI5Rz1g",
        "description": "에너지가 필요할 때! 심장을 울리는 강렬한 비트."
    },
    {
        "id": "1004",
        "title": "Peaceful Moment",
        "artist": "Zen Sounds",
        "genre": ["Ambient", "New Age"],
        "mood_tags": ["CALM", "PEACEFUL", "RELAXED"],
        "file_path": "./music/peaceful_moment.mp3",
        "youtube_link": "https://www.youtube.com/watch?v=F0yU7L0u2QY",
        "description": "고요하고 평화로운 순간을 위한 배경 음악."
    },
    {
        "id": "1005",
        "title": "Morning Jolt",
        "artist": "Wake Up Crew",
        "genre": ["Pop", "Funk"],
        "mood_tags": ["ENERGIZED", "HAPPY"],
        "file_path": "./music/morning_jolt.mp3",
        "youtube_link": "https://www.youtube.com/watch?v=E_M176d63N0",
        "description": "아침잠을 깨우는 활기찬 멜로디!"
    },
    {
        "id": "1006",
        "title": "Deep Contemplation",
        "artist": "Thoughtful Tones",
        "genre": ["Classical", "Instrumental"],
        "mood_tags": ["SAD", "CALM", "CONTEMPLATIVE"],
        "file_path": "./music/deep_contemplation.mp3",
        "youtube_link": "https://www.youtube.com/watch?v=9_d8yYh52rY",
        "description": "깊은 생각에 잠길 때 듣기 좋은 차분한 곡."
    }
]
```

---

#### 2. `moodtune.py` 파일 생성

프로젝트 루트 디렉토리에 `moodtune.py` 파일을 생성하고 다음 코드를 붙여넣으세요.

```python
import json
import random
import webbrowser
import os
import threading
import time

# playsound 라이브러리는 백그라운드에서 실행되기 위한 약간의 트릭이 필요합니다.
# 직접적인 제어(일시정지, 재개)는 어렵고, 재생 후 종료 또는 다음 곡으로 넘어가는 방식으로 구현합니다.
# 더 정교한 오디오 제어를 위해서는 pydub, pygame.mixer 등이 더 적합합니다.
from playsound import playsound

class MusicDatabase:
    """
    음악 데이터를 로드하고 관리하며, 기분 태그에 따라 음악을 검색합니다.
    """
    def __init__(self, db_path='songs.json'):
        self.db_path = db_path
        self.music_data = self._load_music_data()

    def _load_music_data(self):
        """JSON 파일에서 음악 데이터를 로드합니다."""
        try:
            with open(self.db_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except FileNotFoundError:
            print(f"오류: '{self.db_path}' 파일을 찾을 수 없습니다. 음악 데이터베이스가 필요합니다.")
            return []
        except json.JSONDecodeError:
            print(f"오류: '{self.db_path}' 파일이 유효한 JSON 형식이 아닙니다.")
            return []

    def get_all_music(self):
        """모든 음악 데이터를 반환합니다."""
        return self.music_data

    def get_music_by_mood_tag(self, mood_tag):
        """주어진 기분 태그를 포함하는 음악 목록을 반환합니다."""
        return [
            song for song in self.music_data
            if mood_tag in song.get('mood_tags', [])
        ]

class MoodAnalyzer:
    """
    사용자 입력 기분을 표준화된 기분 카테고리로 변환합니다.
    """
    def __init__(self):
        # 사용자가 입력할 수 있는 키워드와 표준 기분 매핑
        self.mood_mappings = {
            "행복": "HAPPY", "신남": "HAPPY", "즐거움": "HAPPY", "기쁨": "HAPPY",
            "슬픔": "SAD", "우울": "SAD", "멜랑꼴리": "SAD", "침울": "SAD",
            "차분": "CALM", "평화": "CALM", "고요": "CALM", "휴식": "CALM",
            "에너지": "ENERGIZED", "활기": "ENERGIZED", "신나는": "ENERGIZED", "파워": "ENERGIZED"
        }
        # 사용자가 선택할 수 있는 표준 기분 목록 (정렬된 키)
        self.standard_mood_options = sorted(list(set(self.mood_mappings.values())))

    def analyze_mood(self, user_input):
        """
        사용자 입력을 분석하여 표준화된 기분 카테고리를 반환합니다.
        숫자 입력 (선택지) 또는 텍스트 키워드 매칭을 지원합니다.
        """
        user_input = user_input.strip().lower()

        # 1. 숫자 입력 (선택지) 처리
        if user_input.isdigit():
            try:
                choice_index = int(user_input) - 1
                if 0 <= choice_index < len(self.standard_mood_options):
                    return self.standard_mood_options[choice_index]
            except ValueError:
                pass # 숫자가 아니거나 범위를 벗어나면 다음 로직으로 넘어감

        # 2. 텍스트 키워드 매칭 처리
        for keyword, standard_mood in self.mood_mappings.items():
            if keyword in user_input:
                return standard_mood

        # 3. 직접 표준 기분 입력 처리 (예: "HAPPY"라고 직접 입력)
        if user_input.upper() in self.standard_mood_options:
            return user_input.upper()

        return None # 매칭되는 기분이 없을 경우

    def get_mood_prompt(self):
        """사용자에게 기분 입력을 위한 프롬프트 메시지를 생성합니다."""
        options_str = ", ".join(
            f"{i+1}. {mood.capitalize()}" for i, mood in enumerate(self.standard_mood_options)
        )
        return (
            "오늘 당신의 기분은 어떠신가요? "
            "(예: 행복, 슬픔, 신남, 차분 등 자유롭게 입력하거나, 다음 중 하나를 선택하세요: "
            f"{options_str})\n> "
        )

class RecommendationEngine:
    """
    기분 데이터를 기반으로 음악을 추천합니다.
    """
    def __init__(self, music_db):
        self.music_db = music_db

    def recommend_music(self, standard_mood, num_recommendations=3):
        """
        표준화된 기분에 맞춰 음악을 추천합니다.
        """
        if not standard_mood:
            return []

        # 해당 기분 태그를 가진 모든 음악을 가져옵니다.
        matching_songs = self.music_db.get_music_by_mood_tag(standard_mood)

        if not matching_songs:
            print(f"'{standard_mood}' 기분에 맞는 음악을 찾을 수 없습니다.")
            return []

        # 필터링된 음악 중에서 무작위로 추천 곡을 선정합니다.
        return random.sample(
            matching_songs,
            min(len(matching_songs), num_recommendations)
        )

class MusicPlayer:
    """
    추천된 음악 정보를 출력하고, 로컬 파일 재생 또는 YouTube 링크를 엽니다.
    """
    def __init__(self):
        self.playback_thread = None
        self.stop_event = threading.Event() # 재생 중지 신호를 위한 이벤트

    def _play_sound_target(self, file_path):
        """playsound를 별도 스레드에서 실행하기 위한 타겟 함수."""
        try:
            playsound(file_path, block=True) # block=True: 재생이 끝날 때까지 대기
        except Exception as e:
            print(f"음악 재생 중 오류가 발생했습니다: {e}")
        finally:
            self.stop_event.set() # 재생이 끝나면 stop_event를 설정

    def display_recommendations(self, music_list):
        """추천된 음악 목록을 사용자에게 보기 좋게 출력합니다."""
        if not music_list:
            print("추천할 음악이 없습니다.")
            return

        print("\n당신의 기분에 맞춰 다음 음악을 추천합니다:")
        for i, song in enumerate(music_list):
            print(f"{i+1}. {song['title']} - {song['artist']} ({', '.join(song['genre'])})")
        print("\n어떤 음악을 들으시겠습니까? (번호 입력 또는 '취소'/'q'):")

    def get_song_choice(self, music_list):
        """사용자로부터 재생할 음악의 선택을 받습니다."""
        while True:
            choice = input("> ").strip()
            if choice.lower() in ['취소', 'q']:
                return None
            if choice.isdigit():
                try:
                    index = int(choice) - 1
                    if 0 <= index < len(music_list):
                        return music_list[index]
                    else:
                        print("유효하지 않은 번호입니다. 다시 입력해주세요.")
                except ValueError:
                    print("숫자를 입력해주세요.")
            else:
                print("유효하지 않은 입력입니다. 번호 또는 '취소'를 입력해주세요.")

    def get_playback_method(self, song):
        """사용자로부터 재생 방식을 선택받습니다."""
        options = []
        if song.get('file_path') and os.path.exists(song['file_path']):
            options.append("1. 로컬 파일 재생")
        if song.get('youtube_link'):
            options.append("2. YouTube 링크 열기")

        if not options:
            print("재생할 수 있는 방법이 없습니다. 다른 곡을 선택해주세요.")
            return None

        print(f"\n'{song['title']} - {song['artist']}'을(를) 어떻게 들으시겠습니까?")
        for option in options:
            print(option)
        print("> ")

        while True:
            choice = input().strip()
            if choice == '1' and "1. 로컬 파일 재생" in options:
                return 'local'
            elif choice == '2' and "2. YouTube 링크 열기" in options:
                return 'youtube'
            else:
                print("유효하지 않은 선택입니다. 다시 입력해주세요.")

    def play_music(self, song, method):
        """선택된 방식으로 음악을 재생하거나 링크를 엽니다."""
        if method == 'local':
            file_path = song.get('file_path')
            if file_path and os.path.exists(file_path):
                print(f"'{song['title']} - {song['artist']}'을(를) 재생합니다...")
                self.stop_event.clear() # 이벤트 초기화
                self.playback_thread = threading.Thread(target=self._play_sound_target, args=(file_path,))
                self.playback_thread.start()
                # 재생이 끝나거나 사용자가 종료할 때까지 대기
                while not self.stop_event.is_set():
                    user_command = input("재생 중... (q: 종료)\n> ").strip().lower()
                    if user_command == 'q':
                        # playsound는 직접 중지 API가 없으므로, 스레드가 종료되기를 기다리거나
                        # 다음 동작으로 넘어가야 합니다. 여기서는 사용자 입력 후 다음 로직으로 진행합니다.
                        print("재생 종료를 요청했습니다. 잠시 후 다음 작업으로 넘어갑니다.")
                        break # 루프를 빠져나가 스레드가 자연스럽게 종료되도록 기다림
                    else:
                        print("유효하지 않은 명령입니다. 'q'를 입력하여 종료하세요.")
                if self.playback_thread and self.playback_thread.is_alive():
                    self.playback_thread.join(timeout=1) # 스레드가 종료될 때까지 최대 1초 대기
                self.playback_thread = None
            else:
                print(f"로컬 파일 경로가 유효하지 않거나 파일을 찾을 수 없습니다: {file_path}")
        elif method == 'youtube':
            youtube_link = song.get('youtube_link')
            if youtube_link:
                print(f"'{song['title']} - {song['artist']}'의 YouTube 링크를 엽니다: {youtube_link}")
                webbrowser.open(youtube_link)
            else:
                print("YouTube 링크를 찾을 수 없습니다.")
        else:
            print("알 수 없는 재생 방식입니다.")


class MoodTuneApp:
    """MoodTune 애플리케이션의 메인 클래스."""
    def __init__(self):
        self.music_db = MusicDatabase()
        self.mood_analyzer = MoodAnalyzer()
        self.recommendation_engine = RecommendationEngine(self.music_db)
        self.music_player = MusicPlayer()

    def run(self):
        """애플리케이션을 실행합니다."""
        print("환영합니다, MoodTune입니다!")
        while True:
            mood_input_prompt = self.mood_analyzer.get_mood_prompt()
            user_mood_input = input(mood_input_prompt)

            if user_mood_input.lower() in ['q', 'exit', '종료']:
                print("MoodTune을 종료합니다. 이용해주셔서 감사합니다!")
                break

            standard_mood = self.mood_analyzer.analyze_mood(user_mood_input)

            if not standard_mood:
                print("죄송합니다, 당신의 기분을 이해할 수 없습니다. 다시 시도해주세요.")
                continue

            recommended_songs = self.recommendation_engine.recommend_music(standard_mood)

            if not recommended_songs:
                continue # 추천할 곡이 없으면 다시 기분 입력으로

            self.music_player.display_recommendations(recommended_songs)
            selected_song = self.music_player.get_song_choice(recommended_songs)

            if not selected_song:
                print("음악 선택을 취소했습니다. 다시 기분 입력을 해주세요.")
                continue

            playback_method = self.music_player.get_playback_method(selected_song)

            if playback_method:
                self.music_player.play_music(selected_song, playback_method)
            else:
                print("선택한 음악을 재생할 수 없습니다. 다른 곡을 선택해주세요.")

            print("\n다른 기분으로 음악을 추천받으시겠습니까? (y/n)")
            continue_choice = input("> ").strip().lower()
            if continue_choice != 'y':
                print("MoodTune을 종료합니다. 이용해주셔서 감사합니다!")
                break

if __name__ == "__main__":
    app = MoodTuneApp()
    app.run()
```

---

### 3. 설치 안내

이 앱을 실행하려면 몇 가지 Python 라이브러리가 필요합니다. 터미널(명령 프롬프트)을 열고 다음 명령어를 입력하여 설치하세요:

```bash
pip install playsound
```

**`playsound` 주의사항:**

*   `playsound`는 OS에 따라 추가적인 오디오 백엔드 라이브러리를 요구할 수 있습니다.
    *   **Windows:** 보통 추가 설치 없이 잘 작동합니다.
    *   **macOS:** `brew install mpg123` 또는 `pip install PyObjC` 가 필요할 수 있습니다.
    *   **Linux:** `sudo apt-get install python3-gi gir1.2-gst-plugins-base-1.0` (Debian/Ubuntu 계열) 또는 `pip install GObject PyGObject` 등 GStreamer 관련 패키지가 필요할 수 있습니다.
*   `playsound`는 재생/정지/일시정지 등의 고급 제어 기능을 직접 제공하지 않습니다. 이 코드에서는 `threading`을 이용하여 백그라운드에서 재생하고, 사용자가 'q'를 입력하면 다음 단계로 넘어가 재생 스레드가 자연스럽게 종료되도록 유도하는 방식으로 구현했습니다. 더 정교한 오디오 제어가 필요하다면 `pydub`와 `simpleaudio` 또는 `pygame.mixer` 라이브러리를 고려해야 합니다.

---

### 4. 사용 방법

1.  위에서 생성한 `songs.json` 파일과 `moodtune.py` 파일이 같은 디렉토리에 있는지 확인합니다.
2.  (선택 사항) 로컬 MP3 재생을 테스트하려면, `music`이라는 폴더를 만들고 그 안에 실제 MP3 파일을 넣은 후 `songs.json`의 `file_path`를 해당 파일 경로로 수정하세요.
3.  터미널에서 해당 디렉토리로 이동하여 다음 명령어를 실행합니다:

    ```bash
    python moodtune.py
    ```

4.  앱이 시작되면, 화면에 표시되는 지시에 따라 현재 기분을 입력하거나 선택합니다.
5.  추천된 음악 목록이 표시되면, 듣고 싶은 음악의 번호를 입력합니다.
6.  로컬 파일로 재생할지, YouTube 링크를 열지 선택합니다.
7.  로컬 재생 중에는 'q'를 입력하여 재생 종료를 요청할 수 있습니다.
8.  재생 후, 다른 기분으로 계속할지 앱을 종료할지 선택합니다.

---

이 코드는 제시된 설계안의 MVP 요건을 충족하며, 향후 확장성을 고려하여 모듈화되어 있습니다. 이제 MoodTune 앱을 직접 실행하고 사용자의 기분에 맞는 음악을 추천받아보세요!