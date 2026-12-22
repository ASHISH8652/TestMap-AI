def cuisine_tokenizer(text):
    return [
        cuisine.strip().lower()
        for cuisine in str(text).split(",")
        if cuisine.strip() and cuisine.strip().lower() != "unknown"
    ]