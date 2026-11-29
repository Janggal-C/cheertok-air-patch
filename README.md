# CheerTok Air 비공식 패치

치어톡 에어(CheerTok Air, 모델 CHP03) 블루투스 리모컨의 비공식 펌웨어 패치예요.
**웹페이지에서 펌웨어를 고르고 버튼만 누르면** 블루투스로 바로 업로드돼요. 컴퓨터나 별도 앱은 필요 없어요.

👉 **패치 페이지: https://janggal-c.github.io/cheertok-air-patch/**

> 제조사(Cheerdots)와 무관한 개인 프로젝트예요. 사용 책임은 본인에게 있어요.

## 이런 분께 필요해요

안드로이드 17(One UI 9) 갤럭시로 업데이트한 뒤로 치어톡의
- **뒤로가기 버튼이 마우스 왼쪽 클릭**으로,
- **홈 버튼이 마우스 오른쪽 클릭**으로

작동하게 됐다면 이 패치로 고칠 수 있어요.

### 원인

치어톡은 연결될 때 폰이 요청하는 통신 크기(ATT MTU)를 보고 OS를 추측해요.
예전 갤럭시는 이 요청을 보내지 않아서 '안드로이드'로 인식됐어요. 그런데 최근 안드로이드는 **MTU 517**을 요청하고, 치어톡 펌웨어는 이걸 **PC(에어마우스)**로 판단해요.
그래서 버튼이 키 대신 마우스 클릭을 보내게 된 거예요.

## 펌웨어 종류

| 펌웨어 | 내용 |
|---|---|
| **뒤로가기/홈 수정** (기본) | 뒤로가기·홈 버튼이 다시 진짜 안드로이드 키로 작동해요. 나머지는 원래 그대로예요 |
| **뒤로가기/홈 수정 + 포인터 고정** (추가 기능) | 위 수정에 카메라 키 포인터 고정을 더해요 |
| **원본 복구** | 제조사 원래 펌웨어 |

### 포인터 고정 (카메라 키)

- **카메라 키를 한 번** 누르면 포인터가 그 자리에 고정돼요. 다시 누르면 해제돼요.
- 고정 중에는 패드를 문질러도 포인터가 안 움직이고, **톡 치면 포인터 자리가 클릭**돼요.
- 소설이나 웹툰 앱에서 포인터를 화면 오른쪽에 두고 고정해두면, 패드 아무 데나 톡톡 쳐서 페이지를 넘길 수 있어요.
- 스크롤은 고정 중에도 그대로 돼요. 누른 뒤 약 0.5초 후에 켜지고 꺼져요(두 번·세 번 누르기 구분 때문).
- 카메라 키 한 번 누르기의 원래 기능(카메라 셔터)은 이 기능으로 대체돼요. 두 번, 세 번, 길게 누르기는 그대로예요.
- 고정 상태는 LED로 표시되지 않아요. 전원을 켜면 해제된 상태로 시작해요.

## 사용법

1. **반드시 모바일 Chrome(크롬)으로** [패치 페이지](https://janggal-c.github.io/cheertok-air-patch/)를 여세요. 블루투스 연결(Web Bluetooth)을 지원하는 브라우저면 다른 것도 가능해요(PC 크롬·엣지 등). 삼성 인터넷, 앱 내장 브라우저(카카오톡·네이버), iOS에서는 작동하지 않아요.
2. 폰 **설정 → 블루투스**에서 치어톡을 **연결 해제**하세요. 기기 삭제는 하지 마세요.
3. 펌웨어 선택 → **치어톡 찾기** → 목록에서 치어톡 선택
4. 동의에 체크하고 **업로드 시작**. 약 25초 걸려요.
5. 끝나면 치어톡 **전원을 껐다 켜고**, 블루투스에서 다시 연결하세요.

업로드 중에 끊겨도 기존 펌웨어는 그대로 유지돼요(Telink OTA는 다른 영역에 먼저 쓰고 검증이 끝난 뒤에 전환해요). 다시 시도하면 돼요.
패치한 치어톡은 nRF Connect 같은 스캐너에서 **CheerTok Mod**라는 이름으로 보여요. 폰의 블루투스 목록은 예전 이름을 기억해서 그대로 보일 수 있어요.

## 주의

- **CheerTok Air (CHP03, 양버튼 모델)** 에서만 테스트했어요. CheerTok Air2/Air Plus(CHP05), 구형 CheerTok(CHP02)에는 쓰지 마세요.
- 테스트 환경: Galaxy (Android 17 / One UI 9), 일반 모드(CheerTok Air) 연결
- 패치하면 PC에 연결했을 때도 뒤로가기·홈이 클릭 대신 키 신호를 보내요.
- 펌웨어 원저작권은 Cheerdots에 있어요. 문제가 되면 내릴게요.

## 패치 내용

바이트 단위 변경 내역은 [docs/PATCHES.md](docs/PATCHES.md)에 있어요.

## 감사

- [pvvx](https://github.com/pvvx): TelinkOTA, TLSR825x OTA Flash Hacker (펌웨어 백업과 OTA 방식 참고)
- [rgov/Ghidra_TELink_TC32](https://github.com/rgov/Ghidra_TELink_TC32): TC32 명령어 표
- [hillofsky/cheertok-recovery](https://github.com/hillofsky/cheertok-recovery): 같은 증상을 앱으로 우회하는 프로젝트. 펌웨어를 건드리고 싶지 않다면 이쪽을 보세요.

## License

웹페이지(`index.html`)와 도구(`tools/`)는 MIT 라이선스예요. `firmware/` 안의 펌웨어는 Cheerdots의 원본 펌웨어와 그 수정본이며, MIT 라이선스 대상이 아니에요.

---

**English:** Unofficial firmware patch for the CheerTok Air (CHP03) Bluetooth remote. It fixes Back/Home being sent as left/right mouse clicks on Android 17 Galaxy phones, because the firmware treats MTU 517 as a PC host. It optionally adds a camera-key pointer lock (tap-to-click only). Flash it from Chrome via Web Bluetooth at the link above. Not affiliated with Cheerdots; use at your own risk.
