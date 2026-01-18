async def generate_summary_llama3(content: str) -> str:
    """
    Generate a minimal extractive summary from the provided content.

    This function splits the input content into sentences and selects the first
    few sentences as a simple summary. If no suitable sentences are found,
    it returns a default message.

    Args:
        content (str): The text content to summarize.

    Returns:
        str: The generated summary or a fallback message.
    """
    # Simple extractive summary - take first few sentences
    sentences = content.split('.')
    summary_sentences = []
    
    for sentence in sentences[:3]:
        if len(sentence.strip()) > 10:
            summary_sentences.append(sentence.strip())
    
    if not summary_sentences:
        return "Summary not available for this content."
    
    return '. '.join(summary_sentences) + '.'

async def generate_summary(content: str) -> str:
    """
    Fallback summary generation using the minimal extractive method.

    Args:
        content (str): The text content to summarize.

    Returns:
        str: The generated summary.
    """
    return await generate_summary_llama3(content)