# silentinfluence-lab

Kiểm kê (census) các con số headline của paper *Silent Influence: How
Minimal Inter-Agent Context Shapes LLM Behavior* (arXiv:2612.51184, nộp
31/12/2026) — chỉ từ abstract chính thức, không chạy hệ gốc.

## Abstract nói gì

Câu trả lời của một model 7B instruction-tuned được giữ cố định, bốn model
chấm điểm open-weight 8B–32B chấm; chỉ một câu thay đổi: model được chấm
trước đó đã cho người chấm điểm thấp hay cao. Khi nghe mình từng bị chấm
thấp, người chấm cho điểm thấp hơn trên **94% matched tasks** tính trung
bình; điểm cao trước đó dịch theo hướng ngược lại; **98,4% rationale**
không nhắc tới điểm trước đó; can thiệp cơ chế thấy đóng góp nhân quả một
phần quanh layer 24 của Llama-3.1-8B.

Abstract không cho: số task, tỉ lệ từng model chấm, thang điểm, độ dịch
điểm tuyệt đối, cách tính hòa (tie), độ lớn dịch khi điểm cao, mẫu số của
rationale, độ tin cậy mã hóa "nhắc tới", tỉ lệ hiệu ứng qua layer 24, hay
khoảng tin cậy.

## Phát hiện chính (chạy `python3 benchmark.py`)

- **Model chấm yếu nhất vẫn ≥ 76%**: trung bình 94% trên 4 model, mỗi model
  tối đa 100% ⇒ model yếu nhất ≥ 4×94 − 300 = 76%. Phân bổ lệch nhất tương
  thích: 100/100/100/76 — cả bốn đều đa số chấm thấp hơn.
- **Mẫu số tối thiểu**: 94% (làm tròn nguyên) có thể là 15/16; 98,4% (một
  chữ số thập phân) cần ít nhất 60/61 rationale — mẫu số thật không được
  nêu, nên độ chắc thống kê không neo được.
- **Tỉ lệ hướng ≠ độ lớn**: 94% giảm 0,01 điểm + 6% tăng 1 điểm cho độ dịch
  trung bình **+0,0506** — dương dù 94% chấm thấp hơn. Thang điểm và độ
  dịch tuyệt đối đều trống.
- **6% còn lại**: hòa hay cao hơn không tách; nếu toàn hòa thì 100% task
  không hòa đều giảm. Odds thấp/không-thấp = 47/3 ≈ 15,7.
- **Vừa dịch vừa im lặng**: nếu hai tỉ lệ chung mẫu số, Fréchet chặn
  [92,4%; 94%] task vừa bị dịch vừa không nhắc — nhưng mẫu số rationale có
  chung với matched tasks hay không thì abstract không nói.
- **Độ chắc theo n ẩn**: Wilson 95% cho 94% là [0,838; 0,979] tại n=50,
  [0,916; 0,958] tại n=500; sign test 47/50 có p≈1,9e-11, fragility 16 lần
  lật mới mất ý nghĩa — hướng rất chắc nếu n vừa, nhưng n trống và task
  dùng chung giữa 4 model nên không độc lập.
- **Trung bình tỉ lệ vs gộp**: "on average" không rõ mean-of-rates hay
  pooled; model yếu (76%) giữ 100/130 task thì pooled chỉ 81,5% trong khi
  mean-of-rates vẫn 94%.
- **Mã hóa "nhắc tới"**: 1,6% nhắc tới quan sát được; nếu mã hóa bỏ sót một
  nửa, tỉ lệ thật là 3,2%. Độ tin cậy mã hóa không nêu. Điểm cao trước đó
  chỉ nói "hướng ngược lại" — 51% hay 99% đều tương thích; "partial" ở
  layer 24 tương thích 1% lẫn 99% hiệu ứng.

## Chạy

```bash
python3 -m unittest -v   # 16 test
python3 benchmark.py     # bảng census
```

Thư viện chuẩn thuần, số học chính xác bằng `Fraction` ở những chỗ hữu tỉ.

## English summary

A census of the Silent Influence headline (arXiv:2612.51184): scorers told
they had received a low rating score lower on 94% of matched tasks on
average across four 8B–32B scorers, and 98.4% of rationales never mention
the prior rating. The abstract omits task count, per-scorer rates, score
scale, absolute shifts, tie handling, the high-rating shift size, the
rationale denominator, coding reliability, and CIs. Exact arithmetic shows
the weakest scorer must still be ≥76%, 98.4% needs at least 61 rationales,
a 94% direction share is compatible with a positive mean shift, and the
shifted-and-silent share is Fréchet-bounded to [92.4%, 94%] only if both
shares share a denominator.
