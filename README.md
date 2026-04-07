# TravelBuddy LangGraph Agent

TravelBuddy la mot agent tu van du lich Viet Nam duoc xay dung bang LangGraph. Agent co the hoi lai khi thieu thong tin, goi tool de tim chuyen bay, tim khach san, va tinh ngan sach cho chuyen di.

## Muc tieu

- Xay dung agent theo mo hinh `LangGraph`
- Su dung tool thay vi tra loi cam tinh
- Ho tro quy trinh multi-step tool chaining
- Giu prompt va ket qua trong pham vi du lich Viet Nam
- In log ro rang ra console de theo doi luong xu ly cua agent

## Tinh nang chinh

- Graph flow: `START -> agent -> tools -> agent`
- 3 tools mock data:
  - `search_flights`
  - `search_hotels`
  - `calculate_budget`
- Agent hoi lai khi nguoi dung chua cung cap du thong tin quan trong
- Logging ro rang trong console:
  - agent nhan input gi
  - model co muon goi tool hay khong
  - tool nao duoc goi
  - tool tra ve ket qua gi
- Co type hints cho state, tools, va cac bien trung gian quan trong

## Cau truc repo

```text
day4_agent/
|-- agent.py
|-- tools.py
|-- system_prompt.txt
|-- test_api.py
|-- test_results.md
|-- requirements.txt
|-- .env
|-- README.md
```

## Kien truc

### 1. `agent.py`

- Dinh nghia `AgentState`
- Khoi tao model va bind tools
- Xay dung graph bang `StateGraph`
- Them logging cho agent node va tool node
- Co logic hoi lai som neu nguoi dung hoi khach san nhung chua ro:
  - thanh pho
  - bao nhieu dem
  - ngan sach bao nhieu

### 2. `tools.py`

Chua mock data va 3 tool:

- `search_flights(origin, destination)`
- `search_hotels(city, max_price_per_night=...)`
- `calculate_budget(total_budget, expenses)`

Ngoai ra file nay con co:

- city normalization
- format tien VND
- parse chuoi tien thanh so nguyen
- logging cho tung buoc trong tool

### 3. `system_prompt.txt`

Chua persona, rules, constraints, tool instructions, va response format cho agent.

## Cai dat

### 1. Tao moi truong ao

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

### 2. Cai dependencies

```powershell
pip install -r requirements.txt
```

### 3. Tao file `.env`

```env
OPENAI_API_KEY=your_api_key_here
```

## Cach chay

Chay trong thu muc repo:

```powershell
cd day4_agent
```

### Test ket noi model

```powershell
python test_api.py
```

### Chay chat agent

```powershell
python agent.py
```

## Vi du hoi dap

### Truong hop thieu thong tin

Nguoi dung:

```text
Tim khach san cho toi
```

Agent se hoi lai theo huong:

```text
Minh can them thong tin truoc khi tim khach san: ban muon o thanh pho nao, o bao nhieu dem, va ngan sach khach san du kien la bao nhieu?
```

### Truong hop du thong tin

Nguoi dung:

```text
Tim khach san o Da Nang 2 dem, ngan sach 1 trieu moi dem
```

Agent se co the goi `search_hotels` de tra ve danh sach khach san phu hop.

## Logging trong console

He thong da duoc them `print` de log luong xu ly quan sat duoc. Vi du:

```text
[Agent] ===== New turn =====
[Agent] Received 1 message(s).
[Agent] Calling model...
[Agent] Model requested 1 tool call(s).
[Tools] Executing tool node...
[Tools] -> search_hotels args={...}
[Tools] <- search_hotels: ...
```

Muc tieu cua phan nay la giup de debug va phu hop tieu chi cham diem "logging ro rang", khong phai in chain-of-thought an cua model.

## Luu y

- Du lieu chuyen bay va khach san la mock data trong `tools.py`
- Agent khong dat ve hay dat phong that, chi mo phong tu van
- Agent chi tu van trong pham vi du lich Viet Nam
- Neu tool khong co du lieu phu hop, agent se thong bao ro thay vi suy doan

## Luu y runtime

Code hien dang su dung `AzureAIOpenAIApiChatModel`. Neu ban gap loi lien quan den `endpoint`, hay kiem tra lai gia tri endpoint trong:

- `agent.py`
- `test_api.py`

Voi Azure AI Foundry OpenAI-compatible service, endpoint thuong can day du duong dan, vi du:

```text
https://<resource>.services.ai.azure.com/openai/v1
```

## Tieu chi ma project dang huong toi

- Setup LangGraph dung
- Tool logic dung va co xu ly loi
- System prompt ro rang, co guardrails
- Agent co the chaining nhieu buoc
- Code sach, co type hints, logging ro rang

## File tham khao

- `test_results.md`: ghi chu hoac ket qua test
- `system_prompt.txt`: prompt va rang buoc cua agent
- `tools.py`: mock data va tool logic
- `agent.py`: graph orchestration
