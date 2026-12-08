# Development Notes

1. Fixed case-sensitive city normalization and city aliases.
2. Fixed experience parsing to select the minimum years.
3. Fixed duplicate detection for case differences and tracking parameters.
4. Preserved all original tests without modification.
5. Added the search() function with city, role and fresher filters.
6. Added a FastAPI GET /jobs endpoint with JSON responses.
7. Added newest-first sorting for search results.
8. Used FastAPI and Uvicorn for API development.
9. Removed no original job records or test cases.