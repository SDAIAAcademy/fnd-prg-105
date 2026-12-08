# Lab 2.1 · your hand count, written before any code (AI off)

Use data/model_cards.json and the counting rules on the lab page. Show your working below the
lines if you like. Replace each ? with a number.

- model_S_parameters: 10583712
- model_S_fp32_MiB: 40.4
- model_S_fp16_MiB: 20.2
- model_M_parameters: 33497600

Working for S: embedding 8000 x 288 = 2304000; per layer 4 x 288 x 288 + 3 x 288 x 768 + 2 x 288
= 995904, times 6 layers = 5975424; final norm 288; output head 2304000.
