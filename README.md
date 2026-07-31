# Telegram FSM Example (python-telegram-bot)

This project demonstrates how to build a Finite-State Machine (FSM) using `ConversationHandler` from `python-telegram-bot`.

**Features**
- Multiple conversation entry points
- Inline keyboard callbacks
- Branching conversation paths
- State transitions
- `context.user_data` for temporary data storage
- Conversation cancellation with `/cancel`
- Ending conversations with `ConversationHandler.END`

**Process**
1. The user starts the bot with `/start`.
2. The bot displays two inline buttons.
3. Each button is an entry point to the same `ConversationHandler`.
4. Depending on which button is pressed, the bot stores the selected action in `context.user_data`.
5. The conversation follows a different sequence of states based on that action.
6. Helper ("ask") functions are responsible only for displaying the next prompt, while the corresponding "save" functions validate/store the user's response and decide which state comes next.
7. The conversation ends by clearing `context.user_data` and returning `ConversationHandler.END`.


P.S.
This is a simplified version of an FSM utilized in @ExBook_uzbot. Feel free to test.
