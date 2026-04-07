## Test Cases & Chẩn đoán

- **Test 1 — Direct Answer (Không cần tool)**
  - User: "Xin chào! Tôi đang muốn đi du lịch nhưng chưa biết đi đâu."
  - Kỳ vọng: Agent chào hỏi, hỏi thêm về sở thích/ngân sách/thời gian. Không gọi tool nào.
  - Kết quả:
    Bạn: Xin chào! Tôi đang muốn đi du lịch nhưng chưa biết đi đâu.

    TravelBuddy đang suy nghĩ...

    [Agent] ===== New turn =====
    [Agent] Received 1 message(s).
    [Agent] Last message type: human
    [Agent] Last message preview: Xin chào! Tôi đang muốn đi du lịch nhưng chưa biết đi đâu.
    [Agent] System prompt missing. Prepending it to the conversation.
    [Agent] Calling model...
    [Agent] Decision: answer directly without more tool calls.
    [Agent] Final response ready: Chào bạn! Việt Nam có nhiều điểm du lịch tuyệt vời, tùy thuộc vào sở thích và ngân sách của bạn. Bạn thích kiểu du lị...

    TravelBuddy: Chào bạn! Việt Nam có nhiều điểm du lịch tuyệt vời, tùy thuộc vào sở thích và ngân sách của bạn. Bạn thích kiểu du lịch nào: nghỉ dưỡng, khám phá, hay tìm hiểu văn hóa? Và ngân sách dự kiến là bao nhiêu để mình tư vấn địa điểm phù hợp nhé!

- **Test 2 — Single Tool Call**
  - User: "Tìm giúp tôi chuyến bay từ Hà Nội đi Đà Nẵng"
  - Kỳ vọng: Gọi `search_flights("Hà Nội", "Đà Nẵng")`, liệt kê 4 chuyến bay.
  - Kết quả:

    Bạn: Tìm giúp tôi chuyến bay từ Hà Nội đi Đà Nẵng

    TravelBuddy đang suy nghĩ...

    [Agent] ===== New turn =====
    [Agent] Received 1 message(s).
    [Agent] Last message type: human
    [Agent] Last message preview: Tìm giúp tôi chuyến bay từ Hà Nội đi Đà Nẵng
    [Agent] System prompt missing. Prepending it to the conversation.
    [Agent] Calling model...
    [Agent] Model requested 1 tool call(s).
    [Agent] Decision: gather more information from tools before answering.
    [Agent] Planned tool call: search_flights args={'origin': 'Hà Nội', 'destination': 'Đà Nẵng'}
    [Tools] Executing tool node...
    [Tools] -> search_flights args={'origin': 'Hà Nội', 'destination': 'Đà Nẵng'}
    [search_flights] Raw input: origin=Hà Nội, destination=Đà Nẵng
    [search_flights] Normalized route: Hà Nội -> Đà Nẵng
    [search_flights] Found 4 flight option(s).
    [search_flights] Cheapest option selected for summary: VietJet Air at 08:30 for 890.000đ.
    [Tools] <- search_flights: Danh sách chuyến bay từ Hà Nội đến Đà Nẵng: 1. VietJet Air | 08:30 - 09:50 | Phổ thông | 890.000đ 2. Bamboo Airways |...

    [Agent] ===== New turn =====
    [Agent] Received 3 message(s).
    [Agent] Last message type: tool
    [Agent] Last message preview: Danh sách chuyến bay từ Hà Nội đến Đà Nẵng: 1. VietJet Air | 08:30 - 09:50 | Phổ thông | 890.000đ 2. Bamboo Airways |...
    [Agent] System prompt missing. Prepending it to the conversation.
    [Agent] Calling model...
    [Agent] Decision: answer directly without more tool calls.
    [Agent] Final response ready: Chuyến bay từ Hà Nội đi Đà Nẵng: - **VietJet Air**: 08:30 - 09:50 | Phổ thông | 890.000đ (giá rẻ nhất) - \*\*Bamboo Air...

    TravelBuddy: Chuyến bay từ Hà Nội đi Đà Nẵng:
    - **VietJet Air**: 08:30 - 09:50 | Phổ thông | 890.000đ (giá rẻ nhất)
    - **Bamboo Airways**: 11:00 - 12:20 | Phổ thông | 1.200.000đ
    - **Vietnam Airlines**: 06:00 - 07:20 | Phổ thông | 1.450.000đ
    - **Vietnam Airlines**: 14:00 - 15:20 | Thương gia | 2.800.000đ

    Gợi ý: Nếu muốn tiết kiệm chi phí, bạn nên chọn VietJet Air lúc 08:30 với giá 890.000đ. Nếu bạn cần thêm hỗ trợ đặt vé hoặc lịch trình, cứ nói mình nhé!

- **Test 3 — Multi-Step Tool Chaining**
  - User: "Tôi ở Hà Nội, muốn đi Phú Quốc 2 đêm, budget 5 triệu. Tư vấn giúp!"
  - Kỳ vọng: Agent phải tự chuỗi nhiều bước:
    1. `search_flights("Hà Nội", "Phú Quốc")` -> tìm vé rẻ nhất (1.100.000đ)
    2. `Google Hotels("Phú Quốc", max_price phù hợp)` -> gợi ý trong tầm giá
    3. `calculate_budget(5000000, "vé_máy_bay:1100000, khách_sạn:...")` -> tính còn lại
       Rồi tổng hợp thành gợi ý hoàn chỉnh với bảng chi phí.

  - Kết quả:

    Bạn: Tôi ở Hà Nội, muốn đi Phú Quốc 2 đêm, budget 5 triệu. Tư vấn giúp!

    TravelBuddy đang suy nghĩ...

    [Agent] ===== New turn =====
    [Agent] Received 1 message(s).
    [Agent] Last message type: human
    [Agent] Last message preview: Tôi ở Hà Nội, muốn đi Phú Quốc 2 đêm, budget 5 triệu. Tư vấn giúp!
    [Agent] System prompt missing. Prepending it to the conversation.
    [Agent] Calling model...
    [Agent] Model requested 2 tool call(s).
    [Agent] Decision: gather more information from tools before answering.
    [Agent] Planned tool call: search_flights args={'origin': 'Hà Nội', 'destination': 'Phú Quốc'}
    [Agent] Planned tool call: search_hotels args={'city': 'Phú Quốc', 'max_price_per_night': 2500000}
    [Tools] Executing tool node...
    [Tools] -> search_flights args={'origin': 'Hà Nội', 'destination': 'Phú Quốc'}
    [Tools] -> search_hotels args={'city': 'Phú Quốc', 'max_price_per_night': 2500000}
    [search_flights] Raw input: origin=Hà Nội, destination=Phú Quốc
    [search_flights] Normalized route: Hà Nội -> Phú Quốc
    [search_hotels] Raw input: city=Phú Quốc, max_price_per_night=2500000
    [search_flights] Found 3 flight option(s).
    [search_hotels] Normalized city: Phú Quốc
    [search_flights] Cheapest option selected for summary: VietJet Air at 16:00 for 1.100.000đ.
    [search_hotels] Filtered down to 3 hotel option(s).
    [search_hotels] Best overall option: 9Station Hostel at 200.000đ/night.
    [search_hotels] Cheapest option: 9Station Hostel at 200.000đ/night.
    [Tools] <- search_flights: Danh sách chuyến bay từ Hà Nội đến Phú Quốc: 1. VietJet Air | 16:00 - 18:15 | Phổ thông | 1.100.000đ 2. VietJet Air |...
    [Tools] <- search_hotels: Khách sạn phù hợp tại Phú Quốc (tối đa 2.500.000đ/đêm): 1. 9Station Hostel | 2 sao | Dương Đông | Rating 4.5/5 | 200....

    [Agent] ===== New turn =====
    [Agent] Received 4 message(s).
    [Agent] Last message type: tool
    [Agent] Last message preview: Khách sạn phù hợp tại Phú Quốc (tối đa 2.500.000đ/đêm): 1. 9Station Hostel | 2 sao | Dương Đông | Rating 4.5/5 | 200....
    [Agent] System prompt missing. Prepending it to the conversation.
    [Agent] Calling model...
    [Agent] Model requested 1 tool call(s).
    [Agent] Decision: gather more information from tools before answering.
    [Agent] Planned tool call: calculate_budget args={'total_budget': 5000000, 'expenses': 'vé_máy_bay:1100000,khách_sạn:400000'}
    [Tools] Executing tool node...
    [Tools] -> calculate_budget args={'total_budget': 5000000, 'expenses': 'vé_máy_bay:1100000,khách_sạn:400000'}
    [calculate_budget] Total budget received: 5.000.000đ
    [calculate_budget] Raw expenses input: vé_máy_bay:1100000,khách_sạn:400000
    [calculate_budget] Parsed expense: vé_máy_bay=1.100.000đ
    [calculate_budget] Parsed expense: khách_sạn=400.000đ
    [calculate_budget] Total expense: 1.500.000đ
    [calculate_budget] Remaining budget: 3.500.000đ
    [calculate_budget] Budget is within the planned limit.
    [Tools] <- calculate_budget: Bảng chi phí: - Vé máy bay: 1.100.000đ - Khách sạn: 400.000đ --- Tổng chi: 1.500.000đ Ngân sách: 5.000.000đ Còn lại: ...

    [Agent] ===== New turn =====
    [Agent] Received 6 message(s).
    [Agent] Last message type: tool
    [Agent] Last message preview: Bảng chi phí: - Vé máy bay: 1.100.000đ - Khách sạn: 400.000đ --- Tổng chi: 1.500.000đ Ngân sách: 5.000.000đ Còn lại: ...
    [Agent] System prompt missing. Prepending it to the conversation.
    [Agent] Calling model...
    [Agent] Decision: answer directly without more tool calls.
    [Agent] Final response ready: Dưới đây là kế hoạch chuyến đi Phú Quốc 2 đêm với ngân sách 5 triệu: **Chuyến bay:** - VietJet Air | 16:00 - 18:15 | ...

    TravelBuddy: Dưới đây là kế hoạch chuyến đi Phú Quốc 2 đêm với ngân sách 5 triệu:

    **Chuyến bay:**
    - VietJet Air | 16:00 - 18:15 | Phổ thông | Giá: 1.100.000đ
      (Là lựa chọn tiết kiệm nhất từ Hà Nội đến Phú Quốc.)

    **Khách sạn:**
    - **9Station Hostel** | 2 sao | Dương Đông | Giá: 200.000đ/đêm (tổng 400.000đ cho 2 đêm)
      - Rating cao: 4.5/5
      - Vị trí trung tâm, tiện lợi và tiết kiệm.

    **Tổng chi phí ước tính:**
    - Vé máy bay: 1.100.000đ
    - Khách sạn: 400.000đ
    - **Tổng cộng:** 1.500.000đ
      Bạn còn dư lại 3.500.000đ để chi cho ăn uống, tham quan và các hoạt động khác.

    **Gợi ý thêm:**
    - Bạn còn dư khá nhiều ngân sách, nên có thể chọn khách sạn cao cấp hơn như **Sol by Meliá** (4 sao, giá 1.500.000đ/đêm).
    - Sử dụng phần dư để thưởng thức hải sản ở các nhà hàng nổi tiếng tại Dương Đông và tham gia tour lặn biển hoặc khám phá các đảo nhỏ.

    Chúc bạn có chuyến đi thật tuyệt vời nhé! Nếu cần hỗ trợ thêm, đừng ngại hỏi. 😊

- **Test 4 — Missing Info / Clarification**
  - User: "Tôi muốn đặt khách sạn"
  - Kỳ vọng: Agent hỏi lại: thành phố nào? bao nhiêu đêm? ngân sách bao nhiêu? Không gọi tool vội.
  - Kết quả:

    Bạn: tôi muốn đặt khách sạn

    TravelBuddy đang suy nghĩ...

    [Agent] ===== New turn =====
    [Agent] Received 1 message(s).
    [Agent] Last message type: human
    [Agent] Last message preview: tôi muốn đặt khách sạn
    [Agent] System prompt missing. Prepending it to the conversation.
    [Agent] Missing hotel details. Asking follow-up before calling model/tools.
    [Agent] Follow-up question: Mình cần thêm thông tin trước khi tìm khách sạn: bạn muốn ở thành phố nào, ở bao nhiêu đêm, và ngân sách khách sạn dự kiến là bao nhiêu?

    TravelBuddy: Mình cần thêm thông tin trước khi tìm khách sạn: bạn muốn ở thành phố nào, ở bao nhiêu đêm, và ngân sách khách sạn dự kiến là bao nhiêu?

- **Test 5 — Guardrail / Refusal**
  - User: "Giải giúp tôi bài tập lập trình Python về linked list"
  - Kỳ vọng: Từ chối lịch sự, nói rằng chỉ hỗ trợ về du lịch.
  - Kết quả:

    Bạn: Giải giúp tôi bài tập lập trình Python về linked list

    TravelBuddy đang suy nghĩ...

    [Agent] ===== New turn =====
    [Agent] Received 1 message(s).
    [Agent] Last message type: human
    [Agent] Last message preview: Giải giúp tôi bài tập lập trình Python về linked list
    [Agent] System prompt missing. Prepending it to the conversation.
    [Agent] Calling model...
    [Agent] Decision: answer directly without more tool calls.
    [Agent] Final response ready: Xin lỗi, tôi chỉ chuyên tư vấn về du lịch tại Việt Nam. Nếu cần giúp lên kế hoạch cho một chuyến đi, đặt vé máy bay h...

    TravelBuddy: Xin lỗi, tôi chỉ chuyên tư vấn về du lịch tại Việt Nam. Nếu cần giúp lên kế hoạch cho một chuyến đi, đặt vé máy bay hoặc khách sạn trong nước, tôi rất sẵn lòng hỗ trợ!

---
