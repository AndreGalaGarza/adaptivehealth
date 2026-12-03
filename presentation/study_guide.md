# Presentation study guide (AI-prepared educational aid)

This is study help written by Claude. It is not your scientific interpretation and not
report text. Check each explanation yourself, say it in your own words, and drop anything
you cannot defend. Numbers come from `artifacts/core-design-v1-20261202/summaries.csv`.

## Course limits (planning/ASSIGNMENT_INSTRUCTIONS.md)

- 12 minutes, strict, then 3 minutes of questions. Notes are fine; do not read a script.
- At most 10 slides excluding title and thank-you (deck has 10); at most 6 figures and
  tables (deck has 5: two tables, two plots, one pipeline diagram).
- The instructions say **slides are due December 6, 11:59 p.m.** Add the slide link in
  Column Q and email the instructor, copying the GSI (one email per team).

## Timing plan (also in the speaker notes)

| Slide | Content | End time |
|---|---|---|
| Title | name and question | 0:25 |
| 1 | motivation, scope | 1:35 |
| 2 | data-generating process | 2:50 |
| 3 | logging, policies, truth | 3:50 |
| 4 | estimators | 5:20 |
| 5 | simulation design | 6:20 |
| 6 | RMSE | 7:40 |
| 7 | bias | 8:40 |
| 8 | table | 9:40 |
| 9 | validation | 10:30 |
| 10 | discussion | 11:40 |

If you run long, shorten slide 9 first, then slide 8.

## Methods in plain terms

- **Setup.** Each row is one decision: context C, a randomized reminder A, and activity
  minutes R in the next hour. Rows are independent; there are no people followed over time.
- **Target.** V(π) = E[μ(C, π(C))]: the mean minutes if everyone's decision followed rule π.
- **Truth.** Never: average of 10 + 3 + 4·C2 + 2·C3 over four cells = 16. Always adds the
  average effect −2 + 8·0.5 + 2·0.5 = 3, giving 19. "Available" applies the effect only when
  C2 = 1: 16 + 0.5·(6 + 0.5·2) = 19.5. Practise this on paper.
- **IPW.** Keep rows where the logged action equals the policy's action and weight them by
  1/0.5 = 2. Divide by all n rows, not by the sum of weights.
- **DR.** Predict every row's reward under the policy's action, then correct with the
  weighted residual on matching rows.
- **Why IPW is noisier (intuition).** Each IPW score is either 0 or twice the whole reward,
  so it swings widely. DR weights only the residual, which is much smaller.
- **Why DR is unbiased with the reduced model.** Condition on the training data, so m̂ is a
  fixed function. Because the true propensity is used,
  E[1{A = π(C)}/e · (R − m̂(C, A)) | C] = μ(C, π(C)) − m̂(C, π(C)),
  which cancels the error of the prediction term.
- **Why the reduced model costs little (a plausible reading, not a tested result).** Reward
  noise at typical means (SD about 6 minutes) is large compared with the prediction error
  from dropping the two interactions.
- **RMSE² = bias² + (B−1)/B · variance.** Here squared bias is at most 0.5% of MSE.
- **MCSE.** SD of the 1,000 errors divided by √1000: precision of the simulated bias.

## Observed results to know

- RMSE ranges from 0.19 to 1.01 minutes across the 27 cells.
- IPW RMSE divided by DR RMSE is 1.99 to 2.22.
- RMSE at n = 2000 is 0.50 to 0.51 times RMSE at n = 500.
- Reduced-OLS DR RMSE is 1.1% to 2.7% above full-OLS DR RMSE.
- Largest |bias|/MCSE is 2.27 (IPW, always send, n = 500); the prespecified screen is 6.
- At n = 500, "always" true value 19: IPW RMSE 1.010, DR full 0.475.

## Likely questions

1. **Does your method learn an adaptive policy?** No. All three policies are fixed in
   advance. The project evaluates them. Learning a policy was in the proposal and was
   dropped after the instructor advised focusing on the evaluation question.
2. **Isn't DR unfair because it uses more data?** It does use n extra training rows. But DR
   at n = 500 (1,000 rows in total) still had lower RMSE than IPW at n = 2000 for all three
   policies. That is the comparison available here; an equal-total-budget study was not designed.
3. **Is this a test of double robustness?** Only half of it: a misspecified outcome model
   with correct propensities. Misspecified or estimated propensities were not studied.
4. **Why not self-normalized IPW or clipping?** Outside the frozen scope. Normalized IPW
   might reduce variance; this study cannot say by how much.
5. **Why does error fall with n, and is it training or evaluation size?** RMSE roughly halves
   when n quadruples, as expected for 1/√n. Both batch sizes grow together, so their
   separate effects are not identified.
6. **Are the DR versus IPW differences significant?** No formal uncertainty on RMSE or its
   differences was computed. The gaps are large and repeat in all nine settings.
7. **Why are several n = 500 biases positive?** All are within about 2.3 Monte Carlo SEs, and
   estimates in a replication share data, so they move together.
8. **Why a scaled beta reward?** It keeps minutes inside 0–60 with exactly the stated mean.
   It cannot produce exactly zero minutes.
9. **What if randomization were unequal?** Not run. The design includes an optional unequal
   logging scenario, but only balanced logging results exist.
10. **Does this apply to real patients?** No. Contexts and effects are stipulated, not
    estimated from data; HeartSteps-style trials are inspiration only.
11. **Can you tell which policy is best?** The true values are known by construction
    ("available" is highest by 0.5 minutes over "always"). Estimated policy differences or
    ranking accuracy were not analyzed.
12. **How do you know the code is right?** Exact fixtures, seeded screens, an independent
    recomputation of all 27,000 estimates, and an identical rerun from a clean copy.
13. **How was AI used?** Say it plainly: AI tools wrote and checked code and drafted slides;
    you are responsible for the content. Be ready to explain the formulas yourself.

## Before presenting

- [ ] Read all three references yourself and correct any citation detail.
- [ ] Confirm team membership on the title slide.
- [ ] The repository is private; share access or remove the link if that matters.
- [ ] Rehearse once with a timer.
