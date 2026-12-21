# What our results say (updated 2026-12-21, 6 mature clips)

Read before picking moments and writing hooks. Data beats taste; low-confidence rules are hints only.

- Use cold_open hook style for better relative performance, as it achieved the highest score among tested styles. (evidence: Clip wojo_clip_2 achieved a score of 1.336 with a cold_open hook.; confidence low)
- Avoid open_loop hook style as it resulted in below-average view scores. (evidence: Clips wojo_clip_1 and boxabl_JbS_VhA0rRo_23 scored 0.782 and 0.64 respectively using open_loop.; confidence low)
- Avoid bold_line hooks about business resistance, as they yielded low view scores. (evidence: Clip wojo_clip_3 scored 0.564 using a bold_line hook.; confidence low)
- Recognize that data volume is extremely small, meaning these insights should be tested further before major strategy shifts. (evidence: Only 6 total clips are present in the dataset across various campaigns.; confidence high)

Hook style weights now: {'cold_open': 1.08, 'bold_line': 0.99, 'open_loop': 0.93, 'reaction_first': 1.0}
