# Postman API Management

Import [Krishi_AI_Integration.postman_collection.json](/d:/project/postman/Krishi_AI_Integration.postman_collection.json) into Postman.

## Variables
- `ml_base`: ML service base URL (default `http://localhost:8000`)
- `backend_base`: Java backend base URL (default `http://localhost:8081`)
- `sample_image_base64`: Base64 image string for vision/disease endpoints

## Recommended Run Order
1. `ML - Health`
2. `ML - Model Status`
3. `ML - Vision Analyze Frame`
4. `ML - Disease Detect`
5. `Backend - Health`
6. `Backend - Save Disease Result`
7. `Backend - Recent Calls`
