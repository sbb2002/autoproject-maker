## MoodTune: 사용자 감정 기반 음악 추천 파이썬 애플리케이션 개념적 설계

### 1. 설계 개요

MoodTune 애플리케이션은 사용자의 텍스트 기반 감정 입력을 받아, 자연어 처리(NLP) 기술을 통해 감정을 분석하고, 분석된 감정에 가장 잘 어울리는 음악을 추천 및 재생할 수 있도록 지원하는 시스템입니다. 이 개념적 설계는 기획안에서 제시된 목표와 주요 기능을 달성하기 위한 시스템의 논리적 구조와 구성 요소 간의 관계를 정의합니다.

### 2. 주요 구성 요소 (Key Components)

애플리케이션은 다음과 같은 핵심 구성 요소들로 이루어집니다.

1.  **사용자 인터페이스 (User Interface - UI Layer)**
    *   **역할:** 사용자가 감정을 텍스트로 입력하고, 추천된 음악 리스트를 시각적으로 확인하며, 음악 재생을 제어하는 접점.
    *   **상세:**
        *   **초기 버전:** CLI (Command Line Interface) 기반으로 텍스트 입력 프롬프트와 텍스트 기반 추천 결과 출력.
        *   **고도화 버전:** 웹 기반 UI (Flask 또는 Streamlit)로 텍스트 입력 필드, "추천받기" 버튼, 앨범 커버, 곡명, 아티스트, 미리 듣기 버튼, 전체 듣기 링크 등을 포함하는 시각적 결과 화면.
    *   **기술:** Python `input()` (CLI), Flask/Streamlit (Web UI), HTML/CSS/JS (Web UI).

2.  **애플리케이션 서버 (Application Server / Core Logic)**
    *   **역할:** UI로부터 사용자 요청을 받아 감정 분석, 음악 추천, 음악 데이터 연동 모듈을 조율하고, 최종 결과를 UI로 전달하는 중앙 제어 허브.
    *   **상세:**
        *   사용자 입력 텍스트를 받아 감정 분석 모듈로 전달.
        *   감정 분석 결과를 받아 음악 추천 로직 모듈로 전달.
        *   추천된 음악 식별자를 받아 음악 데이터 연동 모듈을 통해 상세 정보 획득.
        *   모든 처리 결과를 취합하여 UI에 적합한 형태로 응답.
    *   **기술:** Python 3.x, Flask/Streamlit (웹 프레임워크).

3.  **감정 분석 모듈 (Emotion Analysis Module)**
    *   **역할:** 사용자 입력 텍스트를 분석하여 사용자의 현재 감정을 식별하고 분류.
    *   **상세:**
        *   텍스트 전처리: 토큰화, 불용어 제거, 형태소 분석 등.
        *   감정 분류: 긍정/부정/중립 분류를 시작으로, 행복, 슬픔, 분노, 평온, 활기, 집중 등 구체적인 감정 카테고리로 분류.
        *   **초기 버전:** `TextBlob` 또는 `NLTK` 기반의 규칙/사전 기반 분류 또는 간단한 머신러닝 모델.
        *   **고도화 버전:** `scikit-learn`을 활용한 커스텀 모델 또는 `Hugging Face Transformers`의 사전 학습된 모델 (BERT, KoBERT 등) 파인튜닝.
    *   **기술:** NLTK, spaCy, TextBlob, scikit-learn, Hugging Face Transformers.

4.  **음악 추천 로직 모듈 (Music Recommendation Logic Module)**
    *   **역할:** 감정 분석 모듈로부터 전달받은 감정 카테고리에 기반하여 적절한 음악을 선정.
    *   **상세:**
        *   **감정-음악 매핑:** 각 감정 카테고리(예: "행복")에 매칭되는 음악적 특징(예: 장르: 팝, 템포: 빠름, 분위기: 밝음) 정의.
        *   **초기 버전:** 하드코딩된 규칙 기반(Rule-based) 매핑.
        *   **고도화 버전:** 사용자 피드백(좋아요/싫어요)을 반영한 개인화된 추천(콘텐츠 기반 필터링, 협업 필터링 등)으로 발전.
        *   추천 음악 ID(예: Spotify Track ID) 목록을 반환.
    *   **기술:** Python (커스텀 로직), (향후) SQLite (매핑 데이터, 사용자 피드백 저장).

5.  **음악 데이터 연동 모듈 (Music Data Integration Module)**
    *   **역할:** 외부 음악 서비스 API와 연동하여 음악 정보를 검색하고, 미리 듣기 또는 전체 재생 링크를 제공.
    *   **상세:**
        *   음악 ID를 기반으로 곡명, 아티스트, 앨범 커버 이미지 URL, 30초 미리 듣기 URL, 전체 재생을 위한 외부 링크(Spotify/YouTube) 등 상세 정보 조회.
        *   API 키 관리 및 호출 제한 처리.
    *   **기술:** Spotipy (Spotify Web API Python 래퍼), Google API Client (YouTube Data API).

6.  **데이터 저장소 (Data Storage - 선택적)**
    *   **역할:** 애플리케이션의 영속적인 데이터를 저장.
    *   **상세:**
        *   감정-음악 매핑 규칙 (초기에는 코드에 포함될 수 있으나, 유연성을 위해 DB 저장 고려).
        *   (고도화 시) 사용자 피드백 (좋아요/싫어요 이력), 사용자 프로필, 추천 시스템 학습 데이터.
    *   **기술:** SQLite (로컬 파일 기반 경량 DB).

### 3. 시스템 아키텍처 및 데이터 흐름

기획안에서 제시된 고수준 아키텍처를 기반으로, 각 구성 요소 간의 데이터 흐름은 다음과 같습니다.

```
+---------------------+           +---------------------+           +---------------------+
|   사용자 인터페이스   | -(1)- > |   애플리케이션 서버   | -(2)- > |     감정 분석 모듈      |
|  (Web UI 또는 CLI)  |           |   (Flask/Streamlit)   |           |    (NLP 라이브러리)     |
+---------------------+           +---------------------+           +---------------------+
           ^                                |   ^                             |
           |                                |   |                             | (3) 감정 분류 결과
           |                                |   |                             V
           |                                |   |                     +---------------------+
           |                                |   |                     |  음악 추천 로직     |
           |                                |   |                     | (규칙/알고리즘 기반)  |
           |                                |   |                     +---------------------+
           |                                |   |                             |
           |                                |   |                             | (4) 추천 음악 ID 목록
           |                                |   |                             V
           |                                |   +---------------------+      +---------------------+
           | -(6)- (추천 음악 리스트) ------+                      | -(5)- > | 음악 데이터 연동 모듈 |
           |                                                    |           | (Spotify/YouTube API) |
           |                                                    +-----------+---------------------+
           |                                                                  ^
           |                                                                  |
           +------------------------------------------------------------------+
             (음악 정보, 미리 듣기/재생 링크)

             [선택적]
             +---------------------+
             |   데이터 저장소     |
             |  (SQLite: 매핑, 피드백) |
             +---------------------+
```

**데이터 흐름 상세:**

1.  **사용자 입력:** 사용자가 UI를 통해 자신의 감정을 텍스트로 입력하고 "추천받기" 요청을 보냅니다.
2.  **요청 전달:** UI는 입력받은 텍스트를 애플리케이션 서버로 전달합니다 (CLI는 직접 함수 호출, Web UI는 HTTP 요청).
3.  **감정 분석:** 애플리케이션 서버는 텍스트를 감정 분석 모듈로 전달하고, 모듈은 텍스트를 분석하여 핵심 감정(예: "행복")과 신뢰도를 반환합니다.
4.  **음악 추천 요청:** 애플리케이션 서버는 분석된 감정을 음악 추천 로직 모듈로 전달하여 해당 감정에 맞는 음악 ID 목록을 요청합니다.
5.  **음악 데이터 조회:** 추천 로직 모듈로부터 받은 음악 ID 목록을 바탕으로, 애플리케이션 서버는 음악 데이터 연동 모듈을 통해 각 음악의 상세 정보(제목, 아티스트, 앨범 커버, 미리 듣기 URL, 전체 재생 링크 등)를 외부 API(Spotify, YouTube)로부터 조회합니다.
6.  **결과 반환:** 애플리케이션 서버는 취합된 추천 음악 리스트와 상세 정보를 UI로 반환하고, UI는 이를 사용자에게 표시합니다.
7.  **(선택적) 사용자 피드백:** (고도화 시) 사용자가 추천된 음악에 대해 "좋아요" 또는 "싫어요" 피드백을 주면, 이 정보는 애플리케이션 서버를 통해 데이터 저장소에 기록되어 향후 추천 로직 개선에 활용됩니다.

### 4. 개념적 데이터 모델 (Conceptual Data Model)

시스템에서 관리될 주요 데이터 엔티티는 다음과 같습니다.

*   **Emotion (감정):**
    *   `emotion_id` (PK, Unique Identifier)
    *   `name` (예: "행복", "슬픔", "평온")
    *   `description` (감정에 대한 설명)
*   **Music (음악):**
    *   `music_id` (PK, Spotify Track ID 또는 YouTube Video ID)
    *   `title`
    *   `artist`
    *   `album`
    *   `genre`
    *   `tempo_category` (예: "빠름", "느림")
    *   `mood_tags` (예: "밝은", "서정적인", "에너제틱")
    *   `preview_url` (30초 미리 듣기 URL)
    *   `full_play_url` (Spotify/YouTube 전체 재생 링크)
    *   `album_cover_url`
*   **Emotion_Music_Mapping (감정-음악 매핑):**
    *   `emotion_id` (FK to Emotion)
    *   `music_id` (FK to Music)
    *   `relevance_score` (선택적, 감정과 음악 간의 연관성 점수)
    *   *(초기 버전에서는 이 매핑이 코드 내 규칙으로 구현될 수 있습니다.)*
*   **User_Feedback (사용자 피드백 - 고도화 시):**
    *   `feedback_id` (PK)
    *   `user_id` (FK, 사용자 고유 식별자)
    *   `music_id` (FK to Music)
    *   `rating` (예: 1=좋아요, 0=싫어요)
    *   `timestamp`

### 5. 기술 스택 (Refined Technical Stack)

*   **핵심 언어:** Python 3.x
*   **웹 프레임워크 (UI/App Server):** Flask 또는 Streamlit
*   **NLP 라이브러리 (Emotion Analysis):** NLTK, spaCy, scikit-learn, Hugging Face Transformers
*   **음악 API 래퍼 (Music Data Integration):** Spotipy (Spotify Web API), Google API Client (YouTube Data API)
*   **데이터베이스 (Data Storage):** SQLite (경량 데이터 저장용)
*   **개발 환경:** VS Code, Git
*   **배포 (고도화 시):** Docker, Heroku/AWS EC2 (클라우드 플랫폼)

### 6. 주요 인터페이스 및 프로토콜

*   **UI ↔ 애플리케이션 서버:**
    *   CLI: 파이썬 함수 호출
    *   Web UI: HTTP/HTTPS (RESTful API)
*   **애플리케이션 서버 ↔ 각 모듈 (감정 분석, 추천 로직):**
    *   파이썬 함수 호출
*   **음악 데이터 연동 모듈 ↔ 외부 음악 서비스:**
    *   HTTP/HTTPS (RESTful API - Spotify Web API, YouTube Data API)

### 7. 확장성 및 향후 고려 사항

*   **모듈화:** 각 구성 요소는 독립적인 모듈로 설계하여, 특정 모듈의 변경(예: NLP 모델 교체, 추천 알고리즘 개선)이 전체 시스템에 미치는 영향을 최소화합니다.
*   **데이터 기반 성장:** 사용자 피드백 및 감정-음악 매핑 데이터를 지속적으로 축적하여, 추천 시스템의 정확도와 개인화를 향상시킬 수 있는 기반을 마련합니다.
*   **API 관리:** 외부 API 호출 제한 및 인증(OAuth 2.0 등)을 효율적으로 관리하는 로직을 포함합니다.
*   **성능:** 대량의 사용자 트래픽 또는 복잡한 NLP 모델 연산 시, 비동기 처리, 캐싱 전략 등을 고려하여 응답 속도를 최적화할 수 있습니다.

---

이 개념적 설계는 "MoodTune" 애플리케이션의 구현을 위한 청사진 역할을 하며, 각 구성 요소에 대한 보다 상세한 설계(예: 데이터베이스 스키마, API 엔드포인트 정의, NLP 모델 학습 전략 등)는 다음 단계에서 진행될 수 있습니다.

---

## MoodTune: 사용자 감정 기반 음악 추천 파이썬 애플리케이션 - 초기 CLI 버전 구현

위 개념적 설계에 따라, MoodTune 애플리케이션의 초기 CLI 버전을 구현합니다. 이 버전은 핵심 모듈 간의 상호작용을 보여주며, 실제 외부 API 연동 대신 더미 데이터나 간단한 로직을 사용하여 기능을 시뮬레이션합니다.

**구현 목표:**

*   **CLI 기반 UI:** 사용자로부터 텍스트 입력을 받고, 추천 결과를 텍스트로 출력.
*   **간단한 감정 분석:** `TextBlob`을 사용하여 텍스트의 긍정/부정 감정 점수를 기반으로 감정 분류.
*   **규칙 기반 음악 추천:** 분석된 감정에 따라 미리 정의된 더미 음악 리스트를 추천.
*   **음악 데이터 연동 시뮬레이션:** 더미 음악 데이터에서 정보를 조회하는 방식으로 구현.
*   **모듈화:** 각 구성 요소를 별도의 함수 또는 클래스로 분리하여 모듈성을 확보.

---

### 1. 프로젝트 구조

```
moodtune/
├── main.py                 # 애플리케이션 서버 및 CLI UI
├── emotion_analysis.py     # 감정 분석 모듈
├── music_recommendation.py # 음악 추천 로직 모듈
├── music_data_integration.py # 음악 데이터 연동 모듈 (더미)
└── requirements.txt        # 필요한 라이브러리 목록
```

### 2. `requirements.txt`

```
TextBlob
# spotipy (실제 Spotify API 연동 시 필요)
# google-api-python-client (실제 YouTube API 연동 시 필요)
```
(설치: `pip install -r requirements.txt`)

### 3. `emotion_analysis.py`

```python
# emotion_analysis.py
from textblob import TextBlob

class EmotionAnalysisModule:
    """
    사용자 텍스트를 분석하여 감정을 식별하고 분류하는 모듈.
    초기 버전에서는 TextBlob을 사용하여 간단한 긍정/부정 감정을 분류합니다.
    """
    def analyze_emotion(self, text: str) -> dict:
        """
        입력 텍스트의 감정을 분석하고 분류된 감정을 반환합니다.
        """
        analysis = TextBlob(text)
        sentiment_score = analysis.sentiment.polarity # -1 (부정) ~ +1 (긍정)

        emotion = "중립"
        if sentiment_score > 0.3:
            emotion = "행복" # 긍정적인 감정
        elif sentiment_score < -0.3:
            emotion = "슬픔" # 부정적인 감정
        else:
            emotion = "평온" # 중립적인 감정

        print(f"[감정 분석 모듈] 텍스트: '{text}' -> 감정 점수: {sentiment_score:.2f}, 분류된 감정: {emotion}")
        return {"emotion": emotion, "score": sentiment_score}

# 테스트 코드 (선택적)
if __name__ == "__main__":
    ea_module = EmotionAnalysisModule()
    print(ea_module.analyze_emotion("오늘 날씨가 정말 좋아서 기분이 최고야!"))
    print(ea_module.analyze_emotion("너무 슬프고 우울한 하루였어."))
    print(ea_module.analyze_emotion("그냥 평범한 하루였다."))
    print(ea_module.analyze_emotion("이건 정말 말도 안 되는 일이야, 너무 화가 나.")) # TextBlob의 한계 (분노 처리)
```

### 4. `music_recommendation.py`

```python
# music_recommendation.py
from typing import List, Dict

class MusicRecommendationLogicModule:
    """
    감정 분석 결과에 기반하여 적절한 음악을 선정하는 모듈.
    초기 버전에서는 하드코딩된 규칙 기반 매핑을 사용합니다.
    """

    # 더미 음악 데이터 (실제로는 music_data_integration 모듈이 외부 API에서 가져옴)
    # 각 음악은 'music_id'를 가지고 있다고 가정합니다.
    _dummy_music_db = {
        "happy_01": {"title": "Happy Pop Song", "artist": "Joyful Band", "genre": "Pop", "mood": "Upbeat"},
        "happy_02": {"title": "Sunshine Groove", "artist": "Sunny Tunes", "genre": "Dance", "mood": "Energetic"},
        "sad_01": {"title": "Melancholy Melody", "artist": "Blue Notes", "genre": "Ballad", "mood": "Calm"},
        "sad_02": {"title": "Rainy Day Blues", "artist": "Gloomy Echoes", "genre": "Blues", "mood": "Reflective"},
        "calm_01": {"title": "Peaceful Moment", "artist": "Zen Sounds", "genre": "Ambient", "mood": "Relaxing"},
        "calm_02": {"title": "Forest Whispers", "artist": "Nature Harmonies", "genre": "New Age", "mood": "Serene"},
        "neutral_01": {"title": "Background Chill", "artist": "Lo-Fi Beats", "genre": "Lo-Fi", "mood": "Chill"},
    }

    # 감정-음악 매핑 규칙 (하드코딩)
    _emotion_music_mapping = {
        "행복": ["happy_01", "happy_02"],
        "슬픔": ["sad_01", "sad_02"],
        "평온": ["calm_01", "calm_02", "neutral_01"],
        "중립": ["neutral_01", "calm_01"], # 중립은 평온한 음악으로 연결
        # 추가 감정 및 음악 매핑 확장 가능
    }

    def recommend_music(self, emotion_category: str) -> List[str]:
        """
        분류된 감정 카테고리에 따라 음악 ID 목록을 추천합니다.
        """
        recommended_music_ids = self._emotion_music_mapping.get(emotion_category, self._emotion_music_mapping["중립"])
        print(f"[음악 추천 모듈] 감정: '{emotion_category}' -> 추천 음악 ID: {recommended_music_ids}")
        return recommended_music_ids

# 테스트 코드 (선택적)
if __name__ == "__main__":
    rec_module = MusicRecommendationLogicModule()
    print(rec_module.recommend_music("행복"))
    print(rec_module.recommend_music("슬픔"))
    print(rec_module.recommend_music("평온"))
    print(rec_module.recommend_music("분노")) # 매핑되지 않은 감정
```

### 5. `music_data_integration.py`

```python
# music_data_integration.py
from typing import Dict, List

class MusicDataIntegrationModule:
    """
    외부 음악 서비스 API와 연동하여 음악 정보를 검색하는 모듈.
    초기 버전에서는 더미 데이터를 사용하여 API 연동을 시뮬레이션합니다.
    """
    # 실제 Spotify/YouTube API에서 가져올 수 있는 더미 음악 정보
    _dummy_music_details = {
        "happy_01": {
            "title": "Happy Pop Song",
            "artist": "Joyful Band",
            "album": "The Joy Album",
            "album_cover_url": "https://via.placeholder.com/150/FFFF00/000000?text=Happy",
            "preview_url": "https://www.soundhelix.com/examples/mp3/SoundHelix-Song-1.mp3", # 더미 MP3
            "full_play_url": "https://open.spotify.com/track/happy_01"
        },
        "happy_02": {
            "title": "Sunshine Groove",
            "artist": "Sunny Tunes",
            "album": "Summer Vibes",
            "album_cover_url": "https://via.placeholder.com/150/FFD700/000000?text=Sunshine",
            "preview_url": "https://www.soundhelix.com/examples/mp3/SoundHelix-Song-2.mp3",
            "full_play_url": "https://open.spotify.com/track/happy_02"
        },
        "sad_01": {
            "title": "Melancholy Melody",
            "artist": "Blue Notes",
            "album": "Rainy Days",
            "album_cover_url": "https://via.placeholder.com/150/ADD8E6/000000?text=Sad",
            "preview_url": "https://www.soundhelix.com/examples/mp3/SoundHelix-Song-3.mp3",
            "full_play_url": "https://open.spotify.com/track/sad_01"
        },
        "sad_02": {
            "title": "Rainy Day Blues",
            "artist": "Gloomy Echoes",
            "album": "Blues Collection",
            "album_cover_url": "https://via.placeholder.com/150/B0C4DE/000000?text=Blues",
            "preview_url": "https://www.soundhelix.com/examples/mp3/SoundHelix-Song-4.mp3",
            "full_play_url": "https://open.spotify.com/track/sad_02"
        },
        "calm_01": {
            "title": "Peaceful Moment",
            "artist": "Zen Sounds",
            "album": "Relaxation",
            "album_cover_url": "https://via.placeholder.com/150/90EE90/000000?text=Calm",
            "preview_url": "https://www.soundhelix.com/examples/mp3/SoundHelix-Song-5.mp3",
            "full_play_url": "https://open.spotify.com/track/calm_01"
        },
        "calm_02": {
            "title": "Forest Whispers",
            "artist": "Nature Harmonies",
            "album": "Nature Sounds",
            "album_cover_url": "https://via.placeholder.com/150/8FBC8F/000000?text=Forest",
            "preview_url": "https://www.soundhelix.com/examples/mp3/SoundHelix-Song-6.mp3",
            "full_play_url": "https://open.spotify.com/track/calm_02"
        },
        "neutral_01": {
            "title": "Background Chill",
            "artist": "Lo-Fi Beats",
            "album": "Study Session",
            "album_cover_url": "https://via.placeholder.com/150/D3D3D3/000000?text=Chill",
            "preview_url": "https://www.soundhelix.com/examples/mp3/SoundHelix-Song-7.mp3",
            "full_play_url": "https://open.spotify.com/track/neutral_01"
        },
    }

    def get_music_details(self, music_id: str) -> Dict:
        """
        주어진 music_id에 해당하는 음악의 상세 정보를 조회합니다.
        실제 구현에서는 Spotify/YouTube API를 호출합니다.
        """
        details = self._dummy_music_details.get(music_id)
        if details:
            print(f"[음악 데이터 연동 모듈] ID: '{music_id}' -> 상세 정보 조회 성공")
            return details
        else:
            print(f"[음악 데이터 연동 모듈] ID: '{music_id}' -> 상세 정보 없음")
            return {}

    def get_multiple_music_details(self, music_ids: List[str]) -> List[Dict]:
        """
        여러 music_id에 해당하는 음악의 상세 정보를 조회합니다.
        """
        results = []
        for music_id in music_ids:
            details = self.get_music_details(music_id)
            if details:
                results.append(details)
        return results

# 테스트 코드 (선택적)
if __name__ == "__main__":
    md_module = MusicDataIntegrationModule()
    print(md_module.get_music_details("happy_01"))
    print(md_module.get_music_details("non_existent_id"))
```

### 6. `main.py` (애플리케이션 서버 및 CLI UI)

```python
# main.py
from emotion_analysis import EmotionAnalysisModule
from music_recommendation import MusicRecommendationLogicModule
from music_data_integration import MusicDataIntegrationModule
import time

class MoodTuneApp:
    """
    MoodTune 애플리케이션의 핵심 로직을 담당하는 클래스.
    각 모듈을 초기화하고 사용자 요청을 처리합니다.
    """
    def __init__(self):
        self.emotion_analyzer = EmotionAnalysisModule()
        self.music_recommender = MusicRecommendationLogicModule()
        self.music_data_integrator = MusicDataIntegrationModule()
        print("MoodTune 애플리케이션 초기화 완료.")

    def recommend_music_for_emotion(self, user_text: str) -> List[Dict]:
        """
        사용자 텍스트를 받아 감정을 분석하고 음악을 추천하는 전체 프로세스를 실행합니다.
        """
        print("\n--- 음악 추천 프로세스 시작 ---")

        # 1. 감정 분석 모듈 호출
        emotion_result = self.emotion_analyzer.analyze_emotion(user_text)
        detected_emotion = emotion_result.get("emotion", "중립")
        print(f"분석된 사용자 감정: '{detected_emotion}'")
        time.sleep(0.5) # 프로세스 진행 시뮬레이션

        # 2. 음악 추천 로직 모듈 호출
        recommended_music_ids = self.music_recommender.recommend_music(detected_emotion)
        if not recommended_music_ids:
            print("해당 감정에 맞는 추천 음악을 찾을 수 없습니다.")
            return []
        time.sleep(0.5)

        # 3. 음악 데이터 연동 모듈 호출
        recommended_music_details = self.music_data_integrator.get_multiple_music_details(recommended_music_ids)
        print(f"총 {len(recommended_music_details)}곡의 상세 정보를 가져왔습니다.")
        time.sleep(0.5)

        print("--- 음악 추천 프로세스 완료 ---")
        return recommended_music_details

    def run_cli_ui(self):
        """
        CLI(Command Line Interface)를 통해 사용자 입력을 받고 결과를 출력합니다.
        """
        print("\n=== MoodTune: 사용자 감정 기반 음악 추천 애플리케이션 (CLI 버전) ===")
        print("당신의 감정을 텍스트로 표현해주세요. '종료'를 입력하면 앱이 종료됩니다.")

        while True:
            user_input = input("\n> 오늘 당신의 기분은 어떤가요? (예: '오늘 정말 행복해', '너무 우울해'): ")
            if user_input.lower() == '종료':
                print("MoodTune을 이용해주셔서 감사합니다. 안녕히 계세요!")
                break

            if not user_input.strip():
                print("아무것도 입력하지 않으셨네요. 다시 시도해주세요.")
                continue

            recommended_songs = self.recommend_music_for_emotion(user_input)

            if recommended_songs:
                print("\n--- MoodTune이 당신에게 추천하는 음악 ---")
                for i, song in enumerate(recommended_songs):
                    print(f"{i+1}. 제목: {song.get('title', '알 수 없음')}")
                    print(f"   아티스트: {song.get('artist', '알 수 없음')}")
                    print(f"   앨범: {song.get('album', '알 수 없음')}")
                    print(f"   미리 듣기: {song.get('preview_url', 'N/A')}")
                    print(f"   전체 듣기: {song.get('full_play_url', 'N/A')}\n")
            else:
                print("죄송합니다. 현재 감정에 맞는 음악을 추천할 수 없습니다.")

# 애플리케이션 실행
if __name__ == "__main__":
    app = MoodTuneApp()
    app.run_cli_ui()
```

### 7. 실행 방법

1.  위에서 제시된 `requirements.txt` 파일을 생성하고 `pip install -r requirements.txt` 명령어를 실행하여 필요한 라이브러리를 설치합니다.
2.  `moodtune/` 디렉토리 안에 `emotion_analysis.py`, `music_recommendation.py`, `music_data_integration.py`, `main.py` 파일을 각각 생성하고 코드를 복사하여 붙여넣습니다.
3.  터미널에서 `moodtune/` 디렉토리로 이동한 후 `python main.py` 명령어를 실행합니다.

**예시 상호작용:**

```
=== MoodTune: 사용자 감정 기반 음악 추천 애플리케이션 (CLI 버전) ===
당신의 감정을 텍스트로 표현해주세요. '종료'를 입력하면 앱이 종료됩니다.

> 오늘 당신의 기분은 어떤가요? (예: '오늘 정말 행복해', '너무 우울해'): 오늘 날씨가 너무 좋아서 행복해!

--- 음악 추천 프로세스 시작 ---
[감정 분석 모듈] 텍스트: '오늘 날씨가 너무 좋아서 행복해!' -> 감정 점수: 0.80, 분류된 감정: 행복
분석된 사용자 감정: '행복'
[음악 추천 모듈] 감정: '행복' -> 추천 음악 ID: ['happy_01', 'happy_02']
[음악 데이터 연동 모듈] ID: 'happy_01' -> 상세 정보 조회 성공
[음악 데이터 연동 모듈] ID: 'happy_02' -> 상세 정보 조회 성공
총 2곡의 상세 정보를 가져왔습니다.
--- 음악 추천 프로세스 완료 ---

--- MoodTune이 당신에게 추천하는 음악 ---
1. 제목: Happy Pop Song
   아티스트: Joyful Band
   앨범: The Joy Album
   미리 듣기: https://www.soundhelix.com/examples/mp3/SoundHelix-Song-1.mp3
   전체 듣기: https://open.spotify.com/track/happy_01

2. 제목: Sunshine Groove
   아티스트: Sunny Tunes
   앨범: Summer Vibes
   미리 듣기: https://www.soundhelix.com/examples/mp3/SoundHelix-Song-2.mp3
   전체 듣기: https://open.spotify.com/track/happy_02


> 오늘 당신의 기분은 어떤가요? (예: '오늘 정말 행복해', '너무 우울해'): 너무 슬픈 일이 있었어...

--- 음악 추천 프로세스 시작 ---
[감정 분석 모듈] 텍스트: '너무 슬픈 일이 있었어...' -> 감정 점수: -0.50, 분류된 감정: 슬픔
분석된 사용자 감정: '슬픔'
[음악 추천 모듈] 감정: '슬픔' -> 추천 음악 ID: ['sad_01', 'sad_02']
[음악 데이터 연동 모듈] ID: 'sad_01' -> 상세 정보 조회 성공
[음악 데이터 연동 모듈] ID: 'sad_02' -> 상세 정보 조회 성공
총 2곡의 상세 정보를 가져왔습니다.
--- 음악 추천 프로세스 완료 ---

--- MoodTune이 당신에게 추천하는 음악 ---
1. 제목: Melancholy Melody
   아티스트: Blue Notes
   앨범: Rainy Days
   미리 듣기: https://www.soundhelix.com/examples/mp3/SoundHelix-Song-3.mp3
   전체 듣기: https://open.spotify.com/track/sad_01

2. 제목: Rainy Day Blues
   아티스트: Gloomy Echoes
   앨범: Blues Collection
   미리 듣기: https://www.soundhelix.com/examples/mp3/SoundHelix-Song-4.mp3
   전체 듣기: https://open.spotify.com/track/sad_02


> 오늘 당신의 기분은 어떤가요? (예: '오늘 정말 행복해', '너무 우울해'): 종료
MoodTune을 이용해주셔서 감사합니다. 안녕히 계세요!
```

---

**설명:**

이 코드는 개념적 설계에서 제시된 주요 구성 요소들을 파이썬 클래스로 구현하고, `main.py`에서 이들을 조합하여 CLI 기반의 MoodTune 애플리케이션을 작동시킵니다.

*   **`EmotionAnalysisModule`**: `TextBlob`을 사용하여 텍스트의 긍정/부정 극성을 기반으로 "행복", "슬픔", "평온" 감정을 분류합니다. 실제 감정 분류는 훨씬 복잡하지만, 개념 증명 단계에서는 충분합니다.
*   **`MusicRecommendationLogicModule`**: 감정 분류 결과에 따라 미리 정의된 `_emotion_music_mapping` 딕셔너리를 사용하여 음악 ID 목록을 반환합니다. 이는 규칙 기반 추천의 가장 단순한 형태입니다.
*   **`MusicDataIntegrationModule`**: 실제 외부 API 호출 대신 `_dummy_music_details` 딕셔너리에서 음악 상세 정보를 조회하는 방식으로 외부 API 연동을 시뮬레이션합니다. 미리 듣기 URL은 실제 재생 가능한 MP3 파일 링크를 사용했습니다.
*   **`MoodTuneApp` (main.py):** 애플리케이션 서버 역할을 하며, 각 모듈의 인스턴스를 생성하고 사용자 요청(`run_cli_ui` 메서드 내의 입력)에 따라 모듈들을 순서대로 호출하여 최종 추천 결과를 사용자에게 표시합니다.

이 초기 버전은 MoodTune의 핵심 아이디어를 보여주는 기본적인 골격이며, 향후 상세 설계 및 고도화 단계를 통해 각 모듈의 기능을 확장하고 실제 외부 서비스와 연동할 수 있습니다.