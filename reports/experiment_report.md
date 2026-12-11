# BitScope Experiment Report

## Dataset Overview
- Total samples: 600
- Training samples: 330
- Testing samples: 270
- Statistical features: 17

### Generator Distribution
| Generator | Samples |
|---|---:|
| secure_reference | 100 |
| weak_seed | 100 |
| biased | 100 |
| correlated | 100 |
| repeating | 100 |
| reduced_space | 100 |

## Random Forest
- Accuracy: 0.7815
- Balanced accuracy: 0.8033
- Macro F1: 0.8033

## Isolation Forest
- Accuracy: 0.8111
- Balanced accuracy: 0.7991
- F1: 0.8759

### Detection by Generator
| Generator | Samples | Detected | Detection rate |
|---|---:|---:|---:|
| biased | 40 | 40 | 100.00% |
| correlated | 40 | 40 | 100.00% |
| reduced_space | 50 | 50 | 100.00% |
| repeating | 40 | 40 | 100.00% |
| secure_reference | 50 | 11 | 22.00% |
| weak_seed | 50 | 10 | 20.00% |

## Feature Importance
| Feature | Importance |
|---|---:|
| unique_byte_ratio | 0.130339 |
| four_bit_repetition_ratio | 0.101025 |
| byte_entropy | 0.100073 |
| block_frequency_variance | 0.088431 |
| monobit_statistic | 0.078848 |
| longest_run | 0.078134 |
| lag4_correlation | 0.075863 |
| ones_ratio | 0.061878 |
| zeros_ratio | 0.060903 |
| lag1_correlation | 0.050579 |
| lag2_correlation | 0.043646 |
| runs_count | 0.031381 |
| repeated_pair_ratio | 0.031031 |
| transition_ratio | 0.030726 |
| lag3_correlation | 0.023188 |
| lag8_correlation | 0.013957 |
| sequence_length | 0.000000 |

## Limitations
- Statistical patterns do not prove cryptographic unpredictability.
- Results depend on the controlled generators and test configurations.
- Machine-learning predictions do not prove that a key is compromised.
- Anomaly detection can produce false positives.
