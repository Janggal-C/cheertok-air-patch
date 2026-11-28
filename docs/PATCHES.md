# 패치 내역

대상: CheerTok Air (CHP03) 원본 펌웨어, 92,308 bytes
SHA-256 `5c70a464a52abed18de71785b46e23d742dbd9fd376a8d82f20a1c998e59d6b3`

- 칩: Telink TLSR8251 (TC32 ISA, Thumb-1 계열). 플래시는 0번지에 매핑돼요.
- 펌웨어 끝 4바이트는 CRC-32예요(poly 0xEDB88320, init 0xFFFFFFFF, final xor 없음, 마지막 4바이트를 제외한 전체 대상).
- **주의**: TC32에서 `0x46C0`은 NOP이 아니에요(`tstorerb r0,[r0,#27]`). NOP은 `0x06C0`(`tmov r8,r8`)이에요.

## 1. 뒤로가기/홈 수정 (`cheertok_air_back_home_fix.bin`)

호스트 판별 함수(0xA254)는 ATT MTU 517을 모드 5(PC 에어마우스)로 판단해요. 모드 5에서는 버튼 처리기가 마우스 클릭(0xCB6C 왼쪽, 0xCB5C 오른쪽)을 보내요.
모드 판별은 그대로 두고(모드를 2로 바꾸면 터치가 디지타이저 보고서로 바뀌어서 일반 모드에서 먹통이 돼요), 버튼 분기만 안드로이드 경로로 돌렸어요.

| 주소 | 원본 | 수정 | 설명 |
|---|---|---|---|
| 0xBEA6 | `ec 80` (tj 0xC082) | `ff 87` (tj 0xBEA8) | 뒤로가기: 에어마우스 왼쪽 클릭 대신 AC Back (consumer 0x224) |
| 0xBEE6 | `be 80` (tj 0xC066) | `ff 87` (tj 0xBEE8) | 홈: 에어마우스 오른쪽 클릭 대신 AC Home (consumer 0x223) |
| 0x14AD8 | `CheerTok Air` | `CheerTok Mod` | 광고 이름 (패치 여부 확인용) |
| 끝 4바이트 | | | CRC 재계산 |

## 2. 포인터 고정 (`cheertok_air_pointer_lock.bin`)

1번 패치에 더해요.

- 카메라 키 한 번 누르기 처리기(0xC1E0)는 원래 LED 깜빡임(0x80D0)과 카메라 셔터(0xA438)를 불러요.
- 0xA438 함수(카메라 셔터, 100바이트)는 이 한 곳에서만 불려요. 그래서 이 자리에 새 코드를 넣었어요. 파일 크기를 늘리면 기기의 OTA가 거부해요.
- 상태 플래그는 사용하지 않는 SRAM 0x84B000에 둬요(.bss 끝 0x84A051보다 위). 0x5A면 고정이에요.

| 주소 | 수정 |
|---|---|
| 0xA438~0xA49B | `toggle()`: 플래그를 0x5A ↔ 0으로 전환 / `move_gate(dx,dy)`: 플래그가 0x5A면 이동 보고서를 건너뛰고, 아니면 0xCB7C 호출 |
| 0xAAF0 | `tjl 0xCB7C` → `tjl move_gate`. 포인터 이동 보고서(report ID 3 X/Y, 디버그 문구 `xMove=%d, yMove=%d` 지점) |
| 0xC1E0 | `tjl 0x80D0`(LED) → NOP ×2 |
| 끝 4바이트 | CRC 재계산 |

탭 클릭(0xCADC 경로)과 스크롤(0xCEB8 경로)은 건드리지 않았어요.

## 분석 도구

`tools/tc32dis.py`: 간단한 TC32 역어셈블러. 사용법은 `python3 tools/tc32dis.py fw.bin 0xa254 0xa2c0`
