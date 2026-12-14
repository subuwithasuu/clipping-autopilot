# What our results say (updated 2026-12-14, 6 mature clips)

Read before picking moments and writing hooks. Data beats taste; low-confidence rules are hints only.

- Reduce usage of 'open_loop' hook styles until further testing, as they consistently scored below typical baseline performance. (evidence: Both open_loop clips scored under 1.0: wojo_clip_1 achieved score 0.782 (243 total views) and boxabl_JbS_VhA0rRo_23 achieved score 0.641 (298 total views). Data set contains only 2 open_loop clips.; confidence low)
- Prioritize agency-criticism 'cold_open' hooks for the Jason Wojo campaign over abstract growth advice. (evidence: wojo_clip_2 ('Why most agencies prefer selling air...') had the highest score in the dataset at 1.338 (394 views), compared to wojo_clip_3 ('Why mid sized business owners resist...') which scored 0.564 (129 views). Based on 2 clips.; confidence low)
- For Boxabl clips, prefer direct custom feature 'bold_line' hooks over factory process 'cold_open' hooks. (evidence: boxabl_0Cdqs2Q1Vis_545 (bold_line) scored 1.065 with 432 total views, whereas boxabl_8JMrfSFQdpo_443 (cold_open) scored 0.585 with 214 total views. Based on 2 Boxabl clips.; confidence low)
- Verify and fix Facebook posting/distribution for Jason Wojo campaign clips. (evidence: wojo_clip_1 and wojo_clip_3 earned only 1 Facebook view each (scores 0.782 and 0.564), while wojo_clip_2 got 215 Facebook views and reached a 1.338 score. Based on 3 Jason Wojo clips.; confidence low)

Hook style weights now: {'cold_open': 1.05, 'bold_line': 0.99, 'open_loop': 0.96, 'reaction_first': 1.0}
