# Readability baseline: child-directed vs adult texts

Train+val: 129 texts (97 child, 32 adult) - test: 21 texts (16 child, 5 adult).

| Model                | CV accuracy   | CV macro-F1   |   Test accuracy |   Test macro-F1 |
|:---------------------|:--------------|:--------------|----------------:|----------------:|
| Majority class       | 0.75 ± 0.02   | 0.43 ± 0.01   |            0.76 |            0.43 |
| LogReg: LIX only     | 0.48 ± 0.06   | 0.46 ± 0.06   |            0.43 |            0.42 |
| LogReg: all features | 0.92 ± 0.04   | 0.90 ± 0.04   |            0.81 |            0.77 |

Test accuracy of 'LogReg: all features' per source:

| source               |   test texts |   accuracy |
|:---------------------|-------------:|-----------:|
| corovic_pripovijetke |            5 |       0.8  |
| hr_narodne_price     |            9 |       0.78 |
| price_iz_davnine     |            1 |       0    |
| vuk_pripovijetke     |            6 |       1    |

Logistic-regression coefficients (standardised features; positive = more 'child'). The features are strongly correlated, so read the signs with care; `feature_by_label.md` shows the per-feature differences.

|                  |   coef |
|:-----------------|-------:|
| long_word_share  |  -2.46 |
| avg_word_syll    |  -0.82 |
| avg_word_chars   |   0.1  |
| lix              |   1.09 |
| avg_sentence_len |   1.35 |
