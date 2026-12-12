# Báo cáo cá nhân · Release gate cho trợ lý vận hành LogiX-VN

**Nguyễn Đắc Tuấn Nghĩa · 2A202603442**

Windows, Python 3.12.10 · Email GitHub dùng cho commit: 160333550+dacnghia-lx@users.noreply.github.com · [Repository](https://github.com/dacnghia-lx/K5-Track2-DAY26-NguyenDacTuanNghia-2A202603442-LLMOps-AgentOps-Release-Observability)

## 1. Dữ liệu và kết quả phát hành

Production kết thúc ở v2, digest `sha256:3b27b9c457c58d3e`. MSSV chọn 20 ticket của bộ `ds-8cc397e12d` và biến thể hotfix. Mock dùng seed theo ticket và loại quyết định nên cùng bundle, cùng tập ticket và cùng cấu hình judge sẽ tái tạo được metric. Run ID và trace ID định danh từng lượt chạy. [Registry](../../release/registry.json) · [Audit log](../../release/audit_log.jsonl)

## 2. CP1 · Từ lời chào đến phản hồi người dùng

Các ảnh dưới đây trình bày observation trả về từ Langfuse US, kèm score từ Scores API ở ví dụ 4. Đây là bản xuất dữ liệu của project. Người chấm có thể xem các ảnh trong repo dù không có tài khoản project.

| Ví dụ | Kết quả quan sát | Trace ID và ảnh |
|---|---|---|
| 1 | Cây gọi của `hello_agent` có hai lượt LLM và một lượt gọi tool `say_hello`. | [9698b11fda63e8fa36523476653c8556](../../submission/evidence/cp1-trace-example1.png) |
| 2 | Trace `hello-agent-request` có tag `google-adk`, `cookbook` và metadata `example=named-trace`. | [c145f91366d5b632a18186930c3cb451](../../submission/evidence/cp1-trace-named.png) |
| 3 | Trong `research-pipeline`, researcher dùng 350 token, lưu hai ý vào `research_notes`. Writer dùng 679 token và tóm tắt khả năng theo dõi, gỡ lỗi, tối ưu ứng dụng LLM của Langfuse. | [5a4d9debac10946e764855ac4daeacc0](../../submission/evidence/cp1-trace-pipeline.png) |
| 4 | Score `user-feedback` kiểu NUMERIC bằng 1, comment “The answer was helpful.”, cùng trace ID với span `adk-request`. | [e04e1471043db79d532aa6b0fe6b2f6d](../../submission/evidence/cp1-trace-score.png) |

`propagate_attributes` đặt thuộc tính trong context OTel của tác vụ hiện tại. Example 2 tiêu thụ stream bằng `async for` ngay trong context đó. Wrapper đồng bộ `run()` của ADK tạo luồng chạy riêng cho event loop, nên phụ thuộc vào việc context có được truyền sang luồng ấy hay không. Trace ở hàng 2 xác nhận span nhận được tag và metadata trong lần chạy này.

## 3. CP2 · Baseline và tính bất biến

Digest v1 là `sha256:417e8368e80dc27a`. Model, params, prompt và tools đi vào JSON chuẩn hóa, sắp key cả ở các dict lồng nhau, rồi lấy 16 ký tự hex đầu của SHA-256. Tên, mô tả và commit message là thông tin quản trị. Phép thử đổi riêng temperature của v1 từ 0.2 lên 0.3 khiến CLI từ chối eval vì digest lệch registry. Đã khôi phục nguyên bản v1 sau phép thử. [Log kiểm tra](../../submission/evidence/cp2-immutable.txt)

Trường yếu nhất là priority, đúng 12/20. Cả T002 và T016 đều cần can thiệp để sửa địa chỉ, nhãn chuẩn P2 nhưng v1 trả P3. T016 còn trả escalate=true dù nhãn chuẩn là false. ID tương ứng là `0ad7425517a4dcd90b683e36b0e58233` và `4422c6e97a19960f2c8ef48662c8f913`. [Trace lọc theo v1](../../submission/evidence/cp2-langfuse-filter-v1.png) · [Baseline đủ 20 ticket](../../submission/reports/eval-v1-417e8368.json)

## 4. CP3 · Đủ bằng chứng mới xét chất lượng

Hai lệnh dưới chạy ở gốc repo. Baseline được chấm đủ cả 20 ticket.

```sh
python src/run.py gate --baseline submission/reports/eval-v1-417e8368.json --candidate submission/reports/eval-v1-limit10.json
python src/run.py gate --baseline submission/reports/eval-v1-417e8368.json --candidate submission/reports/eval-v1-temp-b3397584.json
```

Lần đầu trả INCONCLUSIVE vì candidate chỉ có 10 ticket, policy cần ít nhất 15. Dù 10 output đều là JSON hợp lệ, quyết định phát hành phải chờ bổ sung mẫu. Lần hai đủ 20 ticket nhưng temperature 1.2 khiến JSON hợp lệ giảm còn 85% dưới sàn 95%. Score giảm 23,33 điểm phần trăm, vượt mức cho phép 2 điểm. Tool error, tỉ lệ p95 và tỉ lệ cost đều đạt. FAIL ở đây chỉ ra vi phạm đo được. [Log thiếu mẫu](../../submission/evidence/cp3-gate-inconclusive.txt) · [Log bản thử temperature](../../submission/evidence/cp3-gate-scratch.txt)

## 5. CP4 · Thiết kế và promote v2

V2 giữ `logix-mini`, tool và decoding của v1. Prompt mô tả từng mức P1/P2/P3, chỉ rõ điều kiện chuyển cấp và đưa ví dụ hỏi lịch giao là P3. Số ticket đúng priority tăng từ 12 lên 19. Với T016, v2 trả đúng P2 và false trên trace `c73d6568abdd1d4bb616a2da9ff9476b`. [So sánh cùng T016](../../submission/evidence/cp4-trace-v1-vs-v2.png) · [Report v2](../../submission/reports/rel-0cb58028aa-candidate.json)

| Metric trên cùng 20 ticket | v1 | v2 |
|---|---:|---:|
| Score | 70% | 90% |
| Category | 85% | 85% |
| Priority | 60% | 95% |
| Escalate | 65% | 90% |
| JSON hợp lệ | 95% | 95% |
| Tool error | 0% | 0% |
| p95 mô phỏng | 1073,5 ms | 1102,3 ms |
| Chi phí mô phỏng/ticket | 0,000064 USD | 0,000075 USD |

Prompt dài hơn làm p95 tăng 28,8 ms (+2,68%, policy cho tăng 30%) và cost tăng 0,000011 USD/ticket (+17,19%, cho tăng 100%). Với timeout 0,3, judge chỉ chấm 13/20 trên mỗi bản, coverage 65% thấp hơn 90%. Release `rel-1bd239616b` paused, production giữ v1. Khi chấm đủ, `rel-0cb58028aa` đạt cả năm check và promote v2. [Gate khi timeout](../../submission/reports/rel-1bd239616b-gate.json) · [Gate promote](../../submission/reports/rel-0cb58028aa-gate.json)

PR #1 đã merge. Workflow được kích hoạt bằng `workflow_dispatch` trên đúng commit đầu PR, so v2 với registry v1. [PR #1](https://github.com/dacnghia-lx/K5-Track2-DAY26-NguyenDacTuanNghia-2A202603442-LLMOps-AgentOps-Release-Observability/pull/1) · [Ảnh Actions xanh](../../submission/evidence/cp4-pr-green.png) · [Log GitHub](../../submission/evidence/cp4-pr-green.txt)

## 6. CP5 · Sự cố hotfix tăng temperature

`make-fault` sinh v3 có digest `sha256:6d8febed8a08b393`. Diff với v2 cho thấy thay đổi hành vi duy nhất là temperature từ 0.2 lên 1.0. Max tokens vẫn bằng 256. Trong mock, temperature cao làm giảm xác suất chọn đúng nhãn. Trên 20 ticket, priority giảm từ 95% xuống 80%, escalate từ 90% xuống 75%. [Bundle hotfix](../../release/bundles/v3-hotfix.yaml) · [Gate chặn](../../submission/reports/rel-eb7f648151-gate.json)

| Giờ Việt Nam, 13/12/2026 | Sự kiện | Bằng chứng |
|---|---|---|
| 02:24:06 | Gate chặn v3, production giữ v2 | `rel-eb7f648151` |
| 02:24:13 | Chạy thử khẩn cấp theo yêu cầu Sales, chuyển production sang v3 | `rel-0614f1bf7d`, `emergency-promotion-v1`, `INC-3442` |
| 02:24:17 | Eval production xác nhận score 80%, tool error 0%, JSON hợp lệ 95% | [Report production v3](../../submission/reports/eval-v3-hotfix-6d8febed.json) |
| 02:24:18 | Khôi phục nhãn production về v2 | `rel-09546acba8`, cùng ticket |

T016 bị hạ P2 xuống P3 và bị chuyển cấp nhầm. T050 là yêu cầu thông thường có nhãn P3 nhưng v3 nâng lên P2. Hai trace candidate lần lượt là `d193950b9b1f332319564a28e0c6e5c7` và `b268886c69f0449fc813979dd5bb232c`. [Trace T016](../../submission/evidence/cp5-trace-hotfix-1.png) · [Trace T050](../../submission/evidence/cp5-trace-hotfix-2.png)

Hai ngưỡng tuyệt đối sẽ bỏ lọt lỗi vì JSON đạt đúng sàn 95% và tool error 0% dưới trần 5%. Chỉ `score_drop` hỏng: 0,90 − 0,80 = 0,10, gấp năm lần giới hạn 0,02. P95 và cost có tỉ lệ 1,00. PR #2 giữ nguyên trạng thái chưa merge. [PR #2](https://github.com/dacnghia-lx/K5-Track2-DAY26-NguyenDacTuanNghia-2A202603442-LLMOps-AgentOps-Release-Observability/pull/2) · [Ảnh Actions đỏ](../../submission/evidence/cp5-pr-red.png) · [Log GitHub](../../submission/evidence/cp5-pr-red.txt)

Lý do override ghi trong audit là “Sales requests a supervised production trial before the evening support shift”. Quy trình nên giới hạn người được override, yêu cầu ticket, người trực theo dõi và chuẩn bị sẵn version phục hồi. Với thay đổi decoding, nên giữ check tương đối trên cùng ticket và so riêng priority/escalate trước khi mở rộng lưu lượng.

```sh
python src/run.py rollback --to-version 2 --reason "Restore priority and escalation accuracy after confirmed score regression" --ticket INC-3442
```

Lệnh mất 1,034 giây tính cả khởi động CLI. Registry đã có version và digest cũ nên chỉ cần chuyển nhãn và ghi audit, tiết kiệm bước build và deploy lại. [Thời gian đo](../../submission/evidence/cp5-rollback-seconds.txt)

## 7. Bonus · Canary và drift

**B1.** Test tăng tỉ lệ từ 0% lên 100% xác nhận một ticket đang mở vẫn thuộc stable, rồi có thể được gán canary sau khi đóng và mở lại. Test abort kiểm tra thứ tự drain, bỏ qua ticket đã đóng, duy trì cohort của ticket đang xử lý và đưa ticket mới về stable. Dù bucket cố định, ticket ở bucket 15 sẽ vượt ngưỡng 5% nhưng nằm dưới ngưỡng 25%. Lưu assignment ở lượt đầu giữ nguyên hành vi qua hai mức rollout. [Hai test canary](../../tests/test_my_canary.py)

**B2.** PSI = 0,5221. Tỉ trọng giao trễ tăng từ 25% ở mẫu cá nhân lên 57,5% trong toàn bộ dữ liệu peak. Trong phép eval riêng trên 20 ticket peak của MSSV, cùng v2 đạt score 90%, ba field giữ 85%/95%/90%, JSON hợp lệ tăng 95% → 100%, p95 tăng 1102,3 → 1109,6 ms. Drift đã đổi cơ cấu đầu vào, nhưng score tổng của mẫu này vẫn giữ nguyên. Đề xuất theo dõi từ PSI 0,1 và cảnh báo khi trên 0,2 ở hai cửa sổ đủ mẫu liên tiếp, đối chiếu metric từng category trước quyết định rollback. [Phân phối và PSI](../../submission/evidence/b2-drift.txt) · [Eval peak](../../submission/reports/eval-v2-peak.json)

## 8. Khó khăn và cách xử lý

Langfuse EU trả HTTP 401 do project thuộc vùng US. Sau khi xác minh endpoint US và sửa URL trong môi trường cục bộ, đã chạy thành công bốn ví dụ ADK, chạy lại baseline, hai gate và hai lần release v2 có tracing. Audit giữ cả lượt offline trước đó và lần đưa nhãn về v1 để đo lại. Các số liệu và trace trong phần phân tích lấy từ lượt có tracing. Hai version đầu được đăng ký offline nên trường langfuse_version của chúng trong registry cục bộ là null. Sau rollback đã đồng bộ lại nhãn trên Langfuse và đọc lại digest: version 3 của prompt trên Cloud tương ứng v2 cục bộ, cùng digest sha256:3b27b9c457c58d3e. Lệnh đọc trace cũ trả HTTP 410 nên bằng chứng dùng Observations API v2 và Scores API v3. [Tài liệu API](https://langfuse.com/docs/api-and-data-platform/features/public-api)

## 9. Tự đánh giá

Ước lượng C1 9/10, C2 15/15, C3 25/25, C4 19/20, C5 20/20, C6 8/10; tổng 96/100 và bonus 10/10. Đây là tự đánh giá dựa trên test công khai và các lần chạy ghi trong repo. Test ẩn và điểm chính thức do coach xác nhận. Ảnh trace là bản xuất từ API, ảnh CI là trang kết quả Actions. Trạng thái nộp LMS được xác nhận riêng.

Điểm rút ra từ sự cố T016 là JSON hợp lệ và tool hoạt động vẫn có thể đi kèm xếp sai ưu tiên. So cùng ticket với bản production cho thấy cụ thể điều gì bị mất khi tăng temperature.

## 10. Tài liệu và công cụ

Đề bài, checkpoint, policy và rubric trong repo; Langfuse Cookbook liên kết trong mã ADK; dữ liệu ticket giả lập của lab. OpenAI Codex hỗ trợ triển khai code, chạy test và các release, đối chiếu trace, soạn báo cáo và thao tác GitHub.
