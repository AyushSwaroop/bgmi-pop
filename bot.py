import telebot
from telebot import types
import qrcode
from PIL import Image, ImageDraw

TOKEN = "8531300936:AAFGwcG51AXKWkq9v2JIsjn3DITfUfamKNc"

ADMIN_ID = 1957340334
CHANNEL = "@bgmipopstoreee"
UPI = "theogayush@okaxis"

bot = telebot.TeleBot(TOKEN)

user_state = {}
user_data = {}
review_wait = {}
users = set()
order_counter = 1


# MENU
def menu():
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.row("🛒 Buy POP")
    markup.row("⭐ Reviews", "📸 Instagram")
    return markup


# CHECK CHANNEL JOIN
def check_join(uid):
    try:
        member = bot.get_chat_member(CHANNEL, uid)
        if member.status in ["member", "administrator", "creator"]:
            return True
    except:
        pass
    return False


# START
@bot.message_handler(commands=['start'])
def start(m):

    users.add(m.chat.id)

    if not check_join(m.chat.id):

        markup = types.InlineKeyboardMarkup()

        markup.add(
            types.InlineKeyboardButton(
                "📢 Join Channel",
                url="https://t.me/bgmipopstoreee"
            )
        )

        markup.add(
            types.InlineKeyboardButton(
                "✅ I Joined",
                callback_data="check_join"
            )
        )

        bot.send_message(
            m.chat.id,
            "⚠️ Please join our channel first",
            reply_markup=markup
        )
        return

    bot.send_message(
        m.chat.id,
        "🔥 WELCOME TO BGMI POP MARKET",
        reply_markup=menu()
    )


# JOIN CHECK BUTTON
@bot.callback_query_handler(func=lambda call: call.data == "check_join")
def check(call):

    if check_join(call.from_user.id):

        bot.send_message(
            call.message.chat.id,
            "Access granted",
            reply_markup=menu()
        )


# BUY POP
@bot.message_handler(func=lambda m: m.text == "🛒 Buy POP")
def buy(m):

    user_state[m.chat.id] = "bgmiid"

    bot.send_message(
        m.chat.id,
        """STEP 1/5

Enter BGMI ID

⚠️ IMPORTANT

Please enter the BGMI ID in which you want the popularity.

Jis BGMI ID mein aapko popularity chahiye
kripya wahi BGMI ID daale."""
    )


# STEP HANDLER
@bot.message_handler(func=lambda m: m.chat.id in user_state)
def steps(m):

    step = user_state[m.chat.id]

    if step == "bgmiid":

        user_data[m.chat.id] = {"bgmi_id": m.text}

        markup = types.InlineKeyboardMarkup()

        markup.add(
            types.InlineKeyboardButton(
                "✅ Confirm BGMI ID",
                callback_data="confirm_bgmi"
            ),
            types.InlineKeyboardButton(
                "❌ Change ID",
                callback_data="change_bgmi"
            )
        )

        bot.send_message(
            m.chat.id,
            f"Confirm BGMI ID\n\n{m.text}",
            reply_markup=markup
        )

        return


    if step == "bgminame":

        user_data[m.chat.id]["name"] = m.text

        user_state[m.chat.id] = "official"

        bot.send_message(
            m.chat.id,
            "STEP 3/5\nEnter Official Name"
        )

        return


    if step == "official":

        user_data[m.chat.id]["official"] = m.text

        user_state[m.chat.id] = "qty"

        bot.send_message(
            m.chat.id,
            "STEP 4/5\nEnter POP Quantity"
        )

        return


    if step == "qty":

        try:
            qty = int(m.text)
        except:
            bot.send_message(m.chat.id, "❌ Enter numbers only")
            return

        price = int(qty * 0.003)

        user_data[m.chat.id]["qty"] = qty
        user_data[m.chat.id]["price"] = price

        markup = types.InlineKeyboardMarkup()

        markup.add(
            types.InlineKeyboardButton(
                "Confirm Order",
                callback_data="confirm_order"
            )
        )

        bot.send_message(
            m.chat.id,
            f"""ORDER PREVIEW

POP : {qty}
Amount : ₹{price}""",
            reply_markup=markup
        )

        user_state.pop(m.chat.id)


# CONFIRM BGMI
@bot.callback_query_handler(func=lambda call: call.data == "confirm_bgmi")
def confirm_bgmi(call):

    user_state[call.from_user.id] = "bgminame"

    bot.send_message(
        call.from_user.id,
        "STEP 2/5\nEnter BGMI Name"
    )


# CHANGE BGMI
@bot.callback_query_handler(func=lambda call: call.data == "change_bgmi")
def change_bgmi(call):

    user_state[call.from_user.id] = "bgmiid"

    bot.send_message(
        call.from_user.id,
        "Enter BGMI ID again"
    )


# CONFIRM ORDER
@bot.callback_query_handler(func=lambda call: call.data == "confirm_order")
def confirm_order(call):

    uid = call.from_user.id

    price = user_data[uid]["price"]

    upi = f"upi://pay?pa={UPI}&pn=Ayush&am={price}&cu=INR"

    qr = qrcode.make(upi)

    file = f"qr_{uid}.png"

    qr.save(file)

    bot.send_photo(
        uid,
        open(file, "rb"),
        caption=f"Scan QR and pay ₹{price}\nSend payment screenshot"
    )


# SCREENSHOT HANDLER
@bot.message_handler(content_types=["photo"])
def screenshot(m):

    if m.chat.id not in user_data:
        return

    order = user_data[m.chat.id]

    bot.send_message(
        m.chat.id,
        """✅ Payment Screenshot Received

⏳ Processing your payment...
Admin is verifying your payment.

Please wait."""
    )

    markup = types.InlineKeyboardMarkup()

    markup.add(
        types.InlineKeyboardButton(
            "Approve",
            callback_data=f"approve_{m.chat.id}"
        ),
        types.InlineKeyboardButton(
            "Reject",
            callback_data=f"reject_{m.chat.id}"
        )
    )

    bot.send_photo(
        ADMIN_ID,
        m.photo[-1].file_id,
        caption=f"""💰 PAYMENT RECEIVED

User : @{m.from_user.username}
User ID : {m.chat.id}

BGMI ID : {order['bgmi_id']}
BGMI Name : {order['name']}
Official Name : {order['official']}

POP Ordered : {order['qty']}
Payment Amount : ₹{order['price']}
""",
        reply_markup=markup
    )


# INVOICE
def create_invoice(uid, order_id, qty, price):

    img = Image.new("RGB", (600, 350), "white")

    draw = ImageDraw.Draw(img)

    draw.text((40, 40), "BGMI POP INVOICE", (0, 0, 0))
    draw.text((40, 120), f"Order ID : {order_id}", (0, 0, 0))
    draw.text((40, 160), f"POP : {qty}", (0, 0, 0))
    draw.text((40, 200), f"Amount : ₹{price}", (0, 0, 0))
    draw.text((40, 240), "Status : Paid", (0, 0, 0))

    file = f"invoice_{uid}.png"

    img.save(file)

    return file


# APPROVE
@bot.callback_query_handler(func=lambda call: call.data.startswith("approve"))
def approve(call):

    global order_counter

    uid = int(call.data.split("_")[1])

    order = user_data[uid]

    order_id = f"POP-{order_counter:04d}"

    order_counter += 1

    invoice = create_invoice(uid, order_id, order['qty'], order['price'])

    bot.send_photo(
        uid,
        open(invoice, "rb"),
        caption=f"""✅ ORDER CONFIRMED

Your popularity order has been accepted.

⏳ Estimated Delivery Time: 60 Minutes
Please wait while we process your order.

Agar aapko popularity urgently chahiye toh
please contact admin.

Order ID : {order_id}"""
    )

    review_wait[uid] = True


# REVIEW
@bot.message_handler(func=lambda m: m.chat.id in review_wait)
def review(m):

    bot.send_message(
        CHANNEL,
        f"""⭐ CUSTOMER REVIEW

@{m.from_user.username}

{m.text}"""
    )

    bot.send_message(
        m.chat.id,
        "Thanks for your review ❤️"
    )

    review_wait.pop(m.chat.id)


# REVIEWS BUTTON
@bot.message_handler(func=lambda m: m.text == "⭐ Reviews")
def reviews(m):

    bot.send_message(
        m.chat.id,
        "Check reviews\nhttps://t.me/bgmipopstoreee"
    )


# INSTAGRAM
@bot.message_handler(func=lambda m: m.text == "📸 Instagram")
def insta(m):

    bot.send_message(
        m.chat.id,
        "If any query DM us without hesitation!\nhttps://www.instagram.com/ayushswaroop_"
    )


bot.infinity_polling()