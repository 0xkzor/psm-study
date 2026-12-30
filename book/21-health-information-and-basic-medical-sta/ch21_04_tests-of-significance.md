<!-- Park's Textbook of Preventive and Social Medicine (K. Park), 28th ed. 2025. Chapter 21: Health Information and Basic Medical Statistics. Part 4 of 4. Read from page photos by program and checked against them (see CLAUDE_INSTRUCTIONS.md). -->

[p. 994]

## TESTS OF SIGNIFICANCE

We have observed till now that *standard error* indicates how reliable an estimate of the mean is likely to be. The concept of standard error is applied with appropriate formulae to all statistics, i.e., mean, standard deviation, etc. It is proposed to consider briefly the following :-

- (a) Standard Error of the Mean
- (b) Standard Error of Proportion
- (c) Standard Error of Difference
- (d) Standard Error of Difference between two Proportions.

### (a) Standard Error of the Mean

We have already considered in some detail the meaning of the "standard *error* of the mean" which is also called simply the *standard error*, and the distribution of the sample means about the true mean of the universe. In actual practice, we don't take repeated samples usually from a population. We take only one sample from the universe and calculate the mean and standard deviation. The questions that arise are : How accurate is the mean of our sample ? What can be said about the true mean of the universe ? In order to answer these questions, we calculate the standard error of the mean and set up 'confidence limits' within which the mean (µ), of the population (of which we have only one sample) is likely to lie.

*Example* : Let us suppose, we obtained a random sample of 25 males, age 20–24 years whose mean temperature was 98.14 deg. F with a standard deviation of 0.6. What can we say of the true mean of the universe from which the sample was drawn ?

We use the *standard error* as the yard stick :

S.E. x̄ = S/√(η) = 0.6/√(25) = 0.12

We now set up confidence limits on the basis of the normal curve distribution. If the limits are set out at twice the standard error from the mean (95 per cent confidence limits) the range of the population mean would be 98.14 ± (2 x 0.12) = 97.90 deg. F. to 98.38 deg. F. The chances will be only 1 in 20 (P = 0.05) that the population mean would be outside these limits.

Very often we come across in scientific terminology the word 'significant'. When we say that "this difference is [p. 995] significant", we mean that it is unlikely to be merely due to chance. It has become customary to regard as significant, when P<0.05 (1 in 20) and more significant, when P < 0.01 (1 in 100).

### (b) Standard Error of Proportion

Let us suppose, the proportion of males in a certain village was 52 per cent. A random sample of 100 people was taken, and the proportion of males was found to be only 40 per cent. What conclusions could be drawn from the sample ? What possible range of males could we expect in a sample of 100, within 95 per cent confidence limits ?

In an example of this kind, we are not dealing with means but with proportions in a sample and its universe. We may designate these proportions as *p* and *q* and proceed to calculate the standard deviation round that expected 52 per cent. This is called the *standard error of proportion* and is given by the formula :

**Standard Error of Proportion = √( pq / n )**

where *p* = proportion of males; *q* = proportion of females and *n* = size of the sample. Substituting the values, we get :

S.E. (Proportion) = √( 52 × 48 / 100 ) = 5.0

We take two standard errors on either side of 52 as our criterion. That is, If the sample is a truly representative one, we might get by chance a value in the range 52+2 (5) = 62 and 52 – 2 (5) = 42. In other words, the proportion of males in our sample could vary from 42 to 62. Since the observed proportion of males was only 40 per cent and well outside the confidence limits, we consider the difference between the observed and expected values "significant" and is not likely to have arisen by chance. The *relative deviate* in this particular case, in units of a standard error of 5, will be :-

Relative deviate = (52 – 40) / 5 = 2.4

Since the relative deviate exceeded 2, it is obvious in the present example, that the deviation was 'significant'. This significance test is applicable in situations where the population consists of only 2 classes or proportions, e.g., males and females, sick and healthy, successes and failures, etc.

### (c) Standard Error of Difference Between two Means

Very often, in biological work the investigator is faced with the problem of comparing results between two groups. One may be the control group and the other experimental group. The question arises, whether the difference between the means of the two groups is significant to indicate that the samples represent two different universes. We proceed to tackle this problem by calculating the *standard error of difference* between the two means.

Let us suppose, we are testing the effect of a drug on mice. 24 mice, comparable in all respects, were randomly divided into 2 groups. Group A was the control group, i.e., no treatment. The other group, the experimental group was given a drug for a certain period of time. At the end of the experiment, the mice were sacrificed and the kidney of each animal was weighed in milligrams. The effects of the treatment on the kidney weights was as follows :

| | Number | Mean | Standard Deviation |
|---|---|---|---|
| Control group | 12 | 318 | 10.2 |
| Experimental group | 12 | 370 | 24.1 |

Let us determine whether the difference between the kidney weights of the two groups is significant.

We apply the formula for the *standard error of difference between the two means* :

**S.E. (d) between the means = √( σ<sub>1</sub><sup>2</sup> / n<sub>1</sub> + σ<sub>2</sub><sup>2</sup> / n<sub>2</sub> )**

= √( (10.2)<sup>2</sup> / 12 + (24.1)<sup>2</sup> / 12 ) = √( 8.67 + 48.4 ) = √57.07 = 7.5

The standard error of difference between the two means is 7.5. The actual difference between the two means is (370 – 318) = 52, which is more than twice the standard error of difference between the two means, and therefore "significant". We conclude that the treatment affected the kidney weights.

### (d) Standard Error of Difference Between Proportions

Instead of means, sometimes we may have to test the significance of difference between two proportions or ratios to find out if the difference between the two proportions or ratios have occurred by chance. In this case, we calculate the *standard error of difference between two proportions.* [p. 996] Let us suppose, we are making a trial of 2 whooping cough vaccines. The results of the field trial were as follows :

| Confidence limits | Normal deviate (N.D.) = (x – µ) / (σ / √η) | Significance |
|---|---|---|
| µ is outside the 95 per cent confidence limits | N.D. > 2 | P < 0.05 Significant at 5 per cent level |
| µ is just within 95 per cent confidence limits | N.D. = 2 | P = 0.05 Just significant at 5 per cent level |
| µ is within the 95 per cent confidence limits | N.D. < 2 | P > 0.05 Not significant at 5 per cent level |

| Vaccine | No. Vaccinated | No. of Exposures | No. of cases | Attack Rate |
|---|---|---|---|---|
| A | 2,400 | 90 | 22 | 24.4% |
| B | 2,300 | 86 | 14 | 16.2% |

From the above it appears that vaccine B is superior to vaccine A. Is there any significance ?

We calculate the standard error of difference between the two proportions :

**S.E. of Difference between two proportions = √( p<sub>1</sub>q<sub>1</sub> / n<sub>1</sub> + p<sub>2</sub>q<sub>2</sub> / n<sub>2</sub> )**

= √( 24.4 × 75.6 / 90 + 16.2 × 83.8 / 86 ) = √( 20.49 + 15.78 ) = √36.27 = 6.02

The standard error of difference is 6 whereas the observed difference (24.4 – 16.2) was 8.2. In other words, the observed difference between the two groups is less than twice the S.E. of difference, i.e., 2 × 6. We infer that there was no strong evidence of any difference between the efficacy of the two vaccines. Therefore, the observed difference might be easily due to chance.

Alternatively, we can use the CHI-SQUARE (χ<sup>2</sup>) Test in an example of this kind.

## CHI-SQUARE TEST

Chi-square (χ<sup>2</sup>) Test offers an alternate method of testing the significance of difference between two proportions. It has the advantage that it can also be used when more than two groups are to be compared.

Let us consider the previous example : we were making a trial of 2 whooping cough vaccines. The results of the field trial were as below:

| Vaccine | Attacked | Not Attacked | Total | Attack Rate |
|---|---|---|---|---|
| A | 22 | 68 | 90 | 24.4% |
| B | 14 | 72 | 86 | 16.2% |
| Total | 36 | 140 | 176 | – |

Apparently, vaccine B was superior to vaccine A. The question that arises is whether the vaccine B was really superior to vaccine A, or whether the difference was merely due to chance.

### (1) TEST THE 'NULL HYPOTHESIS'

First, we set up a hypothesis, called the *Null Hypothesis* that there was no difference between the effect of the two vaccines, and then proceed to test the hypothesis in quantitative terms. It is done in the following manner :

We first pool the results from the two vaccines. The proportion of people attacked will be 36/176 = 0.204. The proportion of people not attacked will be 140/176 = 0.795. From these proportions, we now calculate the expected number of attacks or cases, and those not attacked. The expected number of attacks by vaccine A will be 90 × 0.204 = 18.36; the expected number not attacked will be 90 × 0.795 = 71.55. Similarly, the expected number of attacks by vaccine B will be 86 × 0.204 = 17.544; the expected number not attacked will be 86 × 0.795 = 68.37 We shall now rewrite the previous table, showing the *observed* (O) and *expected* (E) values in each cell :

| Vaccine | Attacked | Not Attacked |
|---|---|---|
| A | O = 22<br>E = 18.36<br>(difference printed under it: + 3.64) | O = 68<br>E = 71.55<br>(difference printed under it: 3.55) |
| B | O = 14<br>E = 17.54<br>(difference printed under it: – 3.54) | O = 72<br>E = 68.37<br>(difference printed under it: + 3.63) |

### (2) APPLYING THE χ<sup>2</sup> TEST

**χ<sup>2</sup> = Σ (O – E)<sup>2</sup> / E**

χ<sup>2</sup> = (3.64)<sup>2</sup> / 18.36 + (3.55)<sup>2</sup> / 71.55 + (3.54)<sup>2</sup> / 17.54 + (3.63)<sup>2</sup> / 68.37 = 0.72 + 0.17 + 0.71 + 0.19 = 1.79

### (3) FINDING THE DEGREE OF FREEDOM

The next step in the calculation is to find out what is known as the *degree of freedom* (d.f.). This depends upon the number of columns and rows in the original table, and given by the formula :

d.f. = (c – 1) (r – 1); c = Number of columns; r = Number of rows

In our table (cited above), there are two rows (attacked and not attacked) and two columns (vaccine A and vaccine B). It is a 2 × 2 contingency table. The degree of freedom will be :

d.f. = (c – 1) (r – 1) = (2 – 1) (2 – 1) = 1

### (4) PROBABILITY TABLES

We next turn to the published probability tables given below. On referring to χ<sup>2</sup> Table, with 1 *degree of freedom*, the value of χ<sup>2</sup> for a probability of 0.05 is 3.84. Since the observed value (1.79) is much lower we conclude that the *null hypothesis* is true and that vaccine B is not superior to vaccine A. The test is valid only if the expected number in each cell is not less than two.

## CORRELATION AND REGRESSION

### Meaning of Correlation

Often we wish to know whether there is linear relation between two variables, e.g., height and weight, temperature and pulse, age and vital capacity, etc. In order to find out whether there is significant association or not between two variables (we may call them x and y), we calculate what is known as *Co-efficient of Correlation*, which is represented by the symbol "r".

Suppose, we have 2 variables x and y and we have n individuals who have each one reading of x and one reading of y. The correlation coefficient is given by the formula :

**r = Σ (x – x̄) (y – ȳ) / √[ Σ (x – x̄)<sup>2</sup> Σ (y – ȳ)<sup>2</sup> ]**

[p. 997]

![picture of table x1 on p. 997](../../images/21-health-information-and-basic-medical-sta/p0997_tablex1.jpg)

**TABLE OF χ<sup>2</sup> (p. 997): Probability (P)**

| D.F. | .50 | .10 | .05 | .02 | .01 | .005 | .001 |
|---|---|---|---|---|---|---|---|
| 1. | 0.45 | 2.71 | 3.84 | 5.41 | 6.64 | 7.88 | 10.83 |
| 2. | 1.39 | 4.61 | 5.99 | 7.82 | 9.21 | 10.60 | 13.82 |
| 3. | 2.37 | 6.25 | 7.82 | 9.84 | 11.34 | 12.64 | 16.27 |
| 4. | 3.36 | 7.78 | 9.49 | 11.67 | 13.28 | 14.86 | 18.47 |
| 5. | 4.35 | 9.24 | 11.07 | 13.39 | 15.09 | 16.75 | 20.51 |
| 6. | 5.35 | 10.65 | 12.59 | 15.03 | 16.81 | 18.55 | 22.46 |
| 7. | 6.35 | 12.02 | 14.07 | 16.62 | 18.48 | 20.28 | 24.32 |
| 8. | 7.34 | 13.36 | 15.51 | 18.17 | 20.09 | 21.96 | 26.13 |
| 9. | 8.34 | 14.68 | 16.92 | 19.68 | 21.67 | 23.59 | 27.88 |
| 10. | 9.34 | 15.99 | 18.31 | 21.16 | 23.21 | 25.19 | 29.59 |

![picture of table x2 on p. 997](../../images/21-health-information-and-basic-medical-sta/p0997_tablex2.jpg)

**TABLE OF RANDOM NUMBERS* (p. 997)**

| | | | | | | | | | | | | | | |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 76 | 58 | 30 | 83 | 64 | 87 | 29 | 25 | 58 | 84 | 86 | 50 | 60 | 00 | 25 |
| 47 | 56 | 91 | 29 | 34 | 05 | 87 | 31 | 06 | 95 | 12 | 45 | 57 | 09 | 09 |
| 10 | 80 | 21 | 38 | 84 | 90 | 56 | 35 | 03 | 09 | 43 | 12 | 74 | 49 | 14 |
| 00 | 95 | 01 | 31 | 76 | 17 | 16 | 29 | 56 | 63 | 38 | 78 | 94 | 49 | 81 |
| 07 | 28 | 37 | 07 | 61 | 11 | 16 | 36 | 27 | 03 | 78 | 86 | 72 | 04 | 95 |
| 20 | 26 | 36 | 31 | 62 | 68 | 69 | 86 | 95 | 44 | 84 | 95 | 48 | 46 | 45 |
| 31 | 56 | 34 | 19 | 09 | 79 | 57 | 92 | 36 | 59 | 14 | 93 | 87 | 81 | 40 |
| 98 | 40 | 07 | 17 | 81 | 22 | 45 | 44 | 84 | 11 | 24 | 62 | 20 | 42 | 31 |
| 24 | 33 | 45 | 77 | 58 | 80 | 45 | 67 | 93 | 82 | 75 | 70 | 16 | 08 | 24 |
| 01 | 31 | 60 | 10 | 39 | 53 | 58 | 47 | 70 | 93 | 85 | 81 | 56 | 39 | 38 |
| 50 | 78 | 13 | 69 | 36 | 37 | 68 | 53 | 37 | 31 | 71 | 26 | 35 | 03 | 71 |
| 90 | 78 | 50 | 05 | 62 | 77 | 79 | 13 | 57 | 44 | 59 | 60 | 10 | 39 | 66 |
| 46 | 72 | 60 | 18 | 77 | 55 | 66 | 12 | 62 | 11 | 08 | 99 | 55 | 64 | 57 |
| 47 | 21 | 61 | 88 | 32 | 27 | 80 | 30 | 21 | 60 | 10 | 92 | 35 | 36 | 12 |
| 12 | 73 | 73 | 99 | 12 | 49 | 99 | 57 | 94 | 82 | 96 | 88 | 57 | 17 | 91 |
| 23 | 54 | 20 | 83 | 85 | 23 | 86 | 66 | 99 | 07 | 36 | 37 | 34 | 92 | 09 |
| 65 | 76 | 36 | 95 | 90 | 18 | 48 | 27 | 45 | 68 | 27 | 23 | 65 | 30 | 72 |
| 37 | 55 | 85 | 78 | 78 | 01 | 48 | 41 | 19 | 10 | 35 | 19 | 54 | 07 | 73 |

\*Taken from Table XXXIII of : Fisher, R.A. & Yates, F. *Statistical tables for biological, agricultural and medical research*, 6th ed., Longman Group Ltd., London, 1974.

The correlation coefficient r tends to lie between – 1.0 and + 1.0. If r is near + 1, it indicates a strong positive association between x and y i.e., when one variable increases the other variable also increases. A value near – 1 indicates a strong negative association i.e. when one variable increases the other decreases. If r = 0, it indicates there is no association between x and y. There are also tests to show whether or not the correlation could be due to chance. However, it needs to be noted that correlation does not necessarily prove *causation*.

### Meaning of Regression

If we wish to know in an individual case the value of one variable, knowing the value of the other, we calculate what is known as the *regression coefficient* of one measurement to the other. It is customary to denote the independent variate by x and the dependent variate by y. The formula for obtaining the regression coefficient is as follows :

**y = ȳ + b (x – x̄)**

where ȳ = mean of y<sub>1</sub>, y<sub>2</sub>, y<sub>3</sub> ............y<sub>n</sub>

x̄ = mean of x<sub>1</sub>, x<sub>2</sub>, x<sub>3</sub>............x<sub>n</sub>

**b = Σ (x – x̄) (y – ȳ) / Σ (x – x̄)<sup>2</sup>**

The value of b is called the *regression coefficient* of y upon x. Similarly, we can obtain the regression of x upon y.

**x = x̄ + b<sup>1</sup> (y – ȳ)**

**b<sup>1</sup> = Σ (x – x̄) (y – ȳ) / Σ (y – ȳ)<sup>2</sup>**

Where b<sup>1</sup> is the regression coefficient of x upon y. The function of regression is to provide a means of estimating the value of one variable from the value of another.

### References

1. Alderson, M.R. (1974). *WHO Chronicle*, 28 : 52.

2. WHO/EURO (1973). *Conference on Health Information System.*

3. WHO (1976). *WHO Chronicle*, 30 (2) 58.

4. WHO (1977). *Public Health Paper* No.67.

5. WHO (1971). *Techn. Rep. Ser.*, No.472.

6. WHO (1979). *WHO Chronicle*, 33 (5) 177-179.

7. WHO (1981). *Health for All*, Sr.No.4.

8. WHO (1978). *Lay Reporting of Health Information.*

9. WHO (1981). *Health for All*, Sr.No.9.

10. WHO (1952). *Techn. Rep. Ser.*, No.53.

11. WHO (1963). *Techn. Rep. Ser.*, No.261.

12. WHO (1968). *Techn. Rep. Ser.*, No.389.

13. WHO (1967). *Techn. Rep. Ser.*, No.365.

14. Hogarh, J. (1978). *Glossary of Health Care Terminology*, WHO Reg. Office, Europe.

15. WHO (1966). *Techn. Rep. Ser.*, No.336.

16. White, K.L. (1978). *In : Basic Health Care in Developing Countries*, B.S. Hetzel (ed), Oxford.

17. White, K.L. et al (1977). *Public Health Paper* No. 67.

18. Abramson, J.H. (1974). *Survey Methods in Community Medicine*, Edinburgh, Churchill Livingstone.

19. Bancroft, H. (1957). *Introduction to Biostatistics*, Hoeber-Harper. N.Y.
