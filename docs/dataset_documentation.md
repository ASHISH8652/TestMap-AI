# TasteMap AI — Dataset Documentation

## 1. Project Overview

TasteMap AI is an AI-powered restaurant discovery and recommendation project.

The dataset is being prepared for a content-based restaurant recommendation system that will consider cuisine preferences, location, ratings, popularity and budget suitability.

## 2. Dataset Overview

| Metric | Value |
|---|---:|
| Total restaurants | 9,551 |
| Total cities | 141 |
| Total countries | 15 |
| Distinct cuisine labels | 145 |
| Total cuisine assignments | 19,719 |
| Restaurants with ratings | 7,403 |
| Restaurants without ratings | 2,148 |

## 3. Data Quality Investigation

The original dataset was investigated for:

- Missing values
- Duplicate records
- Duplicate restaurant IDs
- Missing cuisine information
- Invalid ratings
- Invalid geographical coordinates
- Zero-coordinate records
- Potential geographical outliers
- Repeated geographical coordinates

## 4. Data Cleaning

The following cleaning operations were performed:

- Standardized column names using snake_case.
- Handled missing cuisine information using an Unknown placeholder.
- Converted relevant fields into appropriate data types.
- Checked duplicate restaurant records and restaurant IDs.
- Preserved restaurants with zero ratings.
- Created flags for rating availability and coordinate availability.
- Preserved the original restaurant records.

Final cleaned dataset: 9,551 rows and 23 columns.

## 5. Geographical Validation

Geographical validation identified:

| Metric | Result |
|---|---:|
| Total restaurants | 9,551 |
| Missing coordinate records | 0 |
| Zero-coordinate records | 499 |
| Invalid coordinate records | 0 |
| Usable location records | 9,052 |
| Repeated coordinate pairs | 228 |
| Potential geographic outliers | 91 |

Repeated coordinates were not automatically removed because multiple restaurants can legitimately share a building or commercial location.

Potential outliers were treated as investigation flags rather than confirmed errors.

The dataset contains some geographical limitations, including locations that require additional verification.

## 6. Feature Engineering

The following 13 features were created:

1. cuisine_text
2. cuisine_list
3. cuisine_count
4. city_clean
5. locality_clean
6. location_text
7. rating_value
8. rating_normalized
9. popularity_score
10. currency_clean
11. budget_category
12. recommendation_text
13. recommendation_location

These features prepare the data for recommendation and ranking operations.

## 7. Exploratory Data Analysis

EDA investigated:

- Restaurant rating distribution
- City-wise restaurant distribution
- Most common cuisines
- Restaurant price ranges
- Restaurant popularity
- Average ratings by price range
- Geographical distribution
- Cost distributions by currency

North Indian, Chinese and Fast Food appeared among the most common cuisines.

The dataset contains restaurants from multiple countries and cities, making location-aware filtering important.

## 8. Final Processed Datasets

Two final datasets were generated.

### A. Restaurant Application Dataset

Filename: taste_map_restaurants.csv

Shape: 9,551 × 22

Purpose:
- Restaurant search
- Restaurant information display
- Location filtering
- Rating display
- Budget filtering
- Map integration

### B. Recommendation Dataset

Filename: taste_map_recommendation_data.csv

Shape: 9,551 × 20

Purpose:
- Cuisine similarity
- Location-aware recommendation
- Rating-based ranking
- Popularity-based ranking
- Budget suitability

## 9. Final Data Quality Results

| Check | Result |
|---|---:|
| Total restaurants | 9,551 |
| Duplicate restaurant IDs | 0 |
| Duplicate rows | 0 |
| Missing restaurant names | 0 |
| Missing cuisine features | 0 |
| Missing rating values | 2,148 |
| Valid geographical coordinates | 9,052 |

Missing rating values are intentional because restaurants with an original rating of zero are treated as unrated.

## 10. Known Dataset Limitations

1. The dataset does not contain user–restaurant interaction history.
2. Collaborative filtering cannot be trained directly from the available dataset.
3. Some restaurants do not have usable geographical coordinates.
4. Potential geographical outliers require additional verification.
5. Restaurant prices use different currencies and must not be compared directly without currency conversion.
6. Restaurant ratings and votes may not represent current customer opinions.
7. The dataset does not provide verified live opening hours, current availability or real-time menu information.

## 11. Recommendation Approach

The initial recommendation system will use content-based filtering.

Potential techniques include:

- TF-IDF vectorization
- Cosine similarity
- Nearest Neighbors
- Feature-based ranking

The recommendation system will combine relevant restaurant characteristics rather than relying on a single rating.

## 12. Conclusion

Phase 1 — Dataset Engineering has prepared the restaurant dataset for the next stage of development.

The project now has separate application and recommendation datasets, documented cleaning decisions, engineered features and initial exploratory analysis.

**Dataset Engineering Status: COMPLETED**
