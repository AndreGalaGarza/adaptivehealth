# Core summary table — core-design-v1-20261202

Balanced logging, B = 1000 replications per n. Units: minutes. Rounded to 4 decimals; `summaries.csv` holds full precision.

| n | policy | estimator | true value | bias | MCSE(bias) | empirical SD | RMSE |
|---|---|---|---|---|---|---|---|
| 500 | never | ipw | 16 | -0.0203 | 0.0258 | 0.8170 | 0.8169 |
| 500 | never | dr_full | 16 | +0.0149 | 0.0122 | 0.3853 | 0.3854 |
| 500 | never | dr_reduced | 16 | +0.0126 | 0.0123 | 0.3895 | 0.3895 |
| 500 | always | ipw | 19 | +0.0722 | 0.0319 | 1.0076 | 1.0096 |
| 500 | always | dr_full | 19 | +0.0324 | 0.0150 | 0.4745 | 0.4754 |
| 500 | always | dr_reduced | 19 | +0.0315 | 0.0153 | 0.4826 | 0.4834 |
| 500 | available | ipw | 19.5 | +0.0321 | 0.0319 | 1.0074 | 1.0074 |
| 500 | available | dr_full | 19.5 | +0.0247 | 0.0144 | 0.4541 | 0.4545 |
| 500 | available | dr_reduced | 19.5 | +0.0231 | 0.0145 | 0.4597 | 0.4600 |
| 1000 | never | ipw | 16 | -0.0084 | 0.0178 | 0.5632 | 0.5629 |
| 1000 | never | dr_full | 16 | +0.0041 | 0.0087 | 0.2751 | 0.2750 |
| 1000 | never | dr_reduced | 16 | +0.0031 | 0.0089 | 0.2824 | 0.2823 |
| 1000 | always | ipw | 19 | +0.0178 | 0.0219 | 0.6924 | 0.6923 |
| 1000 | always | dr_full | 19 | +0.0037 | 0.0106 | 0.3365 | 0.3363 |
| 1000 | always | dr_reduced | 19 | +0.0026 | 0.0108 | 0.3422 | 0.3421 |
| 1000 | available | ipw | 19.5 | +0.0067 | 0.0225 | 0.7115 | 0.7111 |
| 1000 | available | dr_full | 19.5 | +0.0014 | 0.0103 | 0.3244 | 0.3243 |
| 1000 | available | dr_reduced | 19.5 | +0.0008 | 0.0104 | 0.3304 | 0.3303 |
| 2000 | never | ipw | 16 | +0.0016 | 0.0131 | 0.4147 | 0.4145 |
| 2000 | never | dr_full | 16 | -0.0018 | 0.0062 | 0.1951 | 0.1950 |
| 2000 | never | dr_reduced | 16 | -0.0036 | 0.0063 | 0.1997 | 0.1997 |
| 2000 | always | ipw | 19 | +0.0015 | 0.0159 | 0.5017 | 0.5014 |
| 2000 | always | dr_full | 19 | +0.0091 | 0.0076 | 0.2396 | 0.2396 |
| 2000 | always | dr_reduced | 19 | +0.0073 | 0.0077 | 0.2428 | 0.2428 |
| 2000 | available | ipw | 19.5 | -0.0121 | 0.0161 | 0.5103 | 0.5102 |
| 2000 | available | dr_full | 19.5 | +0.0089 | 0.0073 | 0.2293 | 0.2294 |
| 2000 | available | dr_reduced | 19.5 | +0.0071 | 0.0074 | 0.2326 | 0.2326 |
