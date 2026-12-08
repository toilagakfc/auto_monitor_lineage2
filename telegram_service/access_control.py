def is_authorized_chat(update, allowed_chat_id):
    chat = update.effective_chat
    return (
        chat is not None
        and allowed_chat_id is not None
        and str(chat.id) == str(allowed_chat_id).strip()
    )
