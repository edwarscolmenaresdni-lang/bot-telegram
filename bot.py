from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, LabeledPrice
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, PreCheckoutQueryHandler, MessageHandler, filters, ContextTypes

TOKEN = "8567599847:AAHSfJEdEgAvJY7plo0Ik2PfYy5e54zetjM"

BIENVENIDA = (
    "🤖 *IA_REALIST – Servicio de IA Ultra Detallada*\n\n"
    "✨ Generamos imágenes, textos, videos y más con *nivel profesional*.\n"
    "🎨 Máxima calidad | Detalles reales | Entrega en minutos\n\n"
    "⭐ Pagos fáciles con *Telegram Stars*\n\n"
    "👇 Elige tu plan por días:"
)

SERVICIOS = [
    {
        "nombre": "1 Día",
        "precio_stars": 250,
        "detalles": (
            "Acceso rápido por 24h.\n\n"
            "• generaciones de IA\n"
            "• Resolución HD\n"
            "• Soporte básico\n"
            "• Ideal para pruebas"
        ),
        "id": "1dia"
    },
    {
        "nombre": "3 Días",
        "precio_stars": 700,
        "detalles": (
            "Para proyectos cortos.\n\n"
            "• generaciones\n"
            "• Resolución Full HD\n"
            "• Videos cortos incluidos\n"
            "• Soporte prioritario"
        ),
        "id": "3dias"
    },
    {
        "nombre": "7 Días",
        "precio_stars": 1500,
        "detalles": (
            "Acceso completo por una semana.\n\n"
            "• Generaciones ilimitadas\n"
            "• 4K + videos avanzados\n"
            "• API personalizada\n"
            "• Soporte 1:1 + garantía"
        ),
        "id": "7dias"
    }
]

ENLACE_ACTIVACION = "https://t.me/Edwarscolmenares"

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [[InlineKeyboardButton("Ver Planes", callback_data='lista')]]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text(BIENVENIDA, reply_markup=reply_markup, parse_mode='Markdown')

async def lista_servicios(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    keyboard = []
    for s in SERVICIOS:
        btn = InlineKeyboardButton(f"{s['nombre']} → {s['precio_stars']} Stars", callback_data=f"ver_{s['id']}")
        keyboard.append([btn])
    keyboard.append([InlineKeyboardButton("Cancelar", callback_data='inicio')])
    reply_markup = InlineKeyboardMarkup(keyboard)
    await query.edit_message_text("Selecciona tu plan:", reply_markup=reply_markup)

async def ver_detalle(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    servicio_id = query.data.split("_")[1]
    s = next(x for x in SERVICIOS if x["id"] == servicio_id)

    texto = (
        f"*{s['nombre']}* → {s['precio_stars']} Stars\n\n"
        f"{s['detalles']}\n\n"
        "⭐ Pago seguro con Telegram Stars\n"
        "⚡ Acceso inmediato después del pago"
    )
    keyboard = [
        [InlineKeyboardButton("Pagar con Stars", callback_data=f"pagar_{s['id']}")],
        [InlineKeyboardButton("Volver", callback_data='lista')]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await query.edit_message_text(texto, reply_markup=reply_markup, parse_mode='Markdown')

async def pagar_servicio(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    servicio_id = query.data.split("_")[1]
    s = next(x for x in SERVICIOS if x["id"] == servicio_id)

    
    title = f"Acceso IA_REALIST - {s['nombre']}"
    description = s['detalles']
    payload = f"iarealist-{s['id']}-{query.from_user.id}"  
    prices = [LabeledPrice(title, s['precio_stars'] * 1)]  

    await context.bot.send_invoice(
        chat_id=query.from_user.id,
        title=title,
        description=description,
        payload=payload,
        provider_token="",  
        currency="XTR",  
        prices=prices,
        start_parameter="iarealist-payment"
    )

async def precheckout_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.pre_checkout_query
    
    if not query.invoice_payload.startswith('iarealist-'):
        await query.answer(ok=False, error_message="Error en el pago. Intenta de nuevo.")
    else:
        await query.answer(ok=True)

async def successful_payment_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    payment = update.message.successful_payment
    user_id = update.message.from_user.id

    
    if payment.currency == "XTR":
        # Genera enlace de activación
        enlace = ENLACE_ACTIVACION.format(user_id=user_id)
        texto = (
            "🎉 *¡Pago exitoso!* ✅\n\n"
            f"Has comprado: {payment.invoice_payload.split('-')[2]} ({payment.total_amount // 100} Stars)\n\n"
            "🚀 *Tu acceso está listo:*\n"
            f"👉 [Activar IA_REALIST]({enlace})\n\n"
            "¡Empieza a crear con IA ultra realista! Si tienes dudas, escribe /start."
        )
        await update.message.reply_text(texto, parse_mode='Markdown', disable_web_page_preview=False)

async def inicio(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    keyboard = [[InlineKeyboardButton("Ver Planes", callback_data='lista')]]
    await query.edit_message_text(BIENVENIDA, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode='Markdown')

def main():
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(lista_servicios, pattern='lista'))
    app.add_handler(CallbackQueryHandler(ver_detalle, pattern='ver_'))
    app.add_handler(CallbackQueryHandler(pagar_servicio, pattern='pagar_'))
    app.add_handler(CallbackQueryHandler(inicio, pattern='inicio'))
    app.add_handler(PreCheckoutQueryHandler(precheckout_callback))
    app.add_handler(MessageHandler(filters.SUCCESSFUL_PAYMENT, successful_payment_callback))
    print("IA_REALIST Bot con Stars ON")
    app.run_polling()

if __name__ == '__main__':
    main()