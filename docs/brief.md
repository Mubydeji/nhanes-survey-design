# How common are high blood pressure and diabetes among US adults? A brief on NHANES 2017 to 2018

**Finding:** About 34 in 100 US adults had high blood pressure or took medicine for it, and about 13 in 100 had diabetes. Both rise sharply with age. Men and women do not differ by more than the survey can detect.

## Numbers

| Group | High blood pressure | Diabetes |
|---|---|---|
| All adults | 34.0% (30.6 to 37.6) | 13.4% (12.1 to 14.8) |
| Age 18 to 39 | 8.1% (6.4 to 10.2) | 2.9% (2.0 to 4.1) |
| Age 40 to 59 | 36.7% (30.3 to 43.5) | 14.3% (11.5 to 17.7) |
| Age 60 and over | 65.0% (61.0 to 68.8) | 26.6% (24.1 to 29.2) |
| Women | 33.0% (29.7 to 36.5) | 12.5% (10.3 to 15.1) |
| Men | 35.1% (30.9 to 39.5) | 14.4% (12.5 to 16.5) |

Figures in brackets are 95% confidence intervals. The full tables, with sample sizes and design effects, are in `outputs/`.

## What the numbers mean

The survey examined 5,533 adults. Each person stands for many others, so each person carries a weight, and the weights make the sample match the US adult population. A plain average of the 5,533 people would be wrong.

People in the survey are also grouped: they come from 30 sampling areas, two in each of 15 groups. People in one area resemble each other, so the sample holds less information than 5,533 independent people would. The design effect shows by how much. A design effect of 3 means the error margin is as wide as a simple random sample one third the size would give. Here it ranges from 1.5 to 6.6.

Men and women: the intervals overlap for both conditions, so the survey does not show a real difference between them.

## Definitions

- High blood pressure: the average of up to three readings at the survey visit is 140 over 90 or higher, or the person says they take medicine for high blood pressure.
- Diabetes: a doctor told the person they have diabetes, or their HbA1c blood test is 6.5% or higher. People told they have borderline diabetes count as not having it unless the blood test says otherwise.

## Limits

- These are raw weighted percentages, not age-adjusted. Published national figures are often age-adjusted, so they will not match these exactly.
- Blood pressure was measured at one visit. A doctor would normally confirm high blood pressure over several visits, so this measure is not a diagnosis rate.
- The survey also measured fasting glucose in a subsample. This analysis does not use it, so it likely misses some people with undiagnosed diabetes.
- 213 adults had no blood pressure reading and no medicine answer. They are left out of the blood pressure figures.
- The data covers 2017 to 2018 only, and only the US.
