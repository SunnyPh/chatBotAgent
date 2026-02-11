import logging
from telegram import Update
from telegram.ext import ApplicationBuilder, ContextTypes, CommandHandler
from telegram.ext import MessageHandler, filters
from langchain_agent.services.chat_service import send2Agent
from langchain_agent.core.config import Config

TelegramToken = Config.TELEGRAM_TOKEN

# 设置详细日志
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.WARNING
)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        await context.bot.send_message(chat_id=update.effective_chat.id, text="""这里是唐纳德·特朗普，美利坚合众国第45、47任总统，有什么想和我说的吗？""", parse_mode="MarkdownV2")
        print("start命令执行")
    except Exception as e:
        print(f"start命令执行失败: {e}")

async def show_memories(update: Update, context: ContextTypes.DEFAULT_TYPE):
    AImsg = send2Agent("/show_memories")
    await context.bot.send_message(chat_id=update.effective_chat.id, text=AImsg)
    print("show_memories命令执行")
    
async def clean_memories(update: Update, context: ContextTypes.DEFAULT_TYPE):
    AImsg = send2Agent("/clean_memories")
    await context.bot.send_message(chat_id=update.effective_chat.id, text=AImsg)
    print("clean_memories命令执行")
    
async def save_memories(update: Update, context: ContextTypes.DEFAULT_TYPE):
    AImsg = send2Agent("/save_memories")
    await context.bot.send_message(chat_id=update.effective_chat.id, text=AImsg)
    print("save_memories命令执行")
    
async def read_memories(update: Update, context: ContextTypes.DEFAULT_TYPE):
    AImsg = send2Agent("/read_memories")
    await context.bot.send_message(chat_id=update.effective_chat.id, text=AImsg)
    print("read_memories命令执行")

async def echo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        user_input = update.message.text
        print(f"收到消息: {user_input}")
        AImsg = send2Agent(user_input)
        # print(f"聊天ID: {update.effective_chat.id}")
        
        try:
            # 尝试使用 Markdown 发送
            await update.message.reply_text(text=AImsg, parse_mode="Markdown")
            print(f"回复消息(Markdown): {AImsg}")
        except Exception as md_error:
            print(f"Markdown发送失败: {md_error}")
            # 降级为纯文本发送
            await update.message.reply_text(text=AImsg)
            print(f"回复消息(纯文本): {AImsg}")
            
    except Exception as e:
        logging.error(f"Echo handler error: {e}")

def run_bot():
    if not TelegramToken:
        print("Error: TELEGRAM_TOKEN not found in configuration.")
        return

    application = ApplicationBuilder().token(TelegramToken).build()
    # start_handler = CommandHandler('start', start)
    # application.add_handler(start_handler)
    
    application.add_handler(CommandHandler('start', start))
    application.add_handler(CommandHandler('read_memories', read_memories))
    application.add_handler(CommandHandler('clean_memories', clean_memories))
    application.add_handler(CommandHandler('save_memories', save_memories))
    application.add_handler(CommandHandler('show_memories', show_memories))
    
    echo_handler = MessageHandler(filters.TEXT & ~filters.COMMAND, echo)
    application.add_handler(echo_handler)
    
    print("开始轮询...")
    application.run_polling()

if __name__ == '__main__':
    run_bot()
