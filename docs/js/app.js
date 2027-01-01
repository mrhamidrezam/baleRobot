/**
 * baleRobot Interactive Documentation Engine
 * Handles: Live Search, Method Filtering (Table + Mobile Cards), Interactive Phone Simulator,
 * Sync/Async Switcher, Scroll Progress, Back-to-Top, and Keyboard Navigation.
 */

document.addEventListener('DOMContentLoaded', () => {
  // 1. All 72 Bale API Methods Dataset
  const API_METHODS = [
    { name: 'create_forum_topic', result: 'ForumTopic', bale: 'createForumTopic', cat: 'chat', args: 'chat_id, name', desc: 'ساخت موضوع در گفتگوی خصوصی', exclusive: false },
    { name: 'edit_forum_topic', result: 'bool', bale: 'editForumTopic', cat: 'chat', args: 'chat_id, message_thread_id, *, name=None', desc: 'تغییر نام موضوع', exclusive: false },
    { name: 'delete_forum_topic', result: 'bool', bale: 'deleteForumTopic', cat: 'chat', args: 'chat_id, message_thread_id', desc: 'حذف موضوع', exclusive: false },
    { name: 'set_my_commands', result: 'bool', bale: 'setMyCommands', cat: 'bot', args: 'commands', desc: 'جایگزینی فهرست فرمان‌ها برای همه کاربران', exclusive: false },
    { name: 'get_my_commands', result: 'list[BotCommand]', bale: 'getMyCommands', cat: 'bot', args: '', desc: 'گرفتن فهرست فرمان‌ها', exclusive: false },
    { name: 'delete_my_commands', result: 'bool', bale: 'deleteMyCommands', cat: 'bot', args: '', desc: 'پاک کردن فهرست فرمان‌ها', exclusive: false },
    { name: 'set_my_settings', result: 'bool', bale: 'setMySettings', cat: 'bot', args: '*, can_join_groups=None, has_topics_enabled=None, allows_users_to_create_topics=None', desc: 'تنظیم عضویت در گروه و موضوع‌های گفتگوی خصوصی', exclusive: false },
    { name: 'set_my_name', result: 'bool', bale: 'setMyName', cat: 'bot', args: 'name', desc: 'تغییر نام بازو', exclusive: false },
    { name: 'get_my_name', result: 'BotName', bale: 'getMyName', cat: 'bot', args: '', desc: 'خواندن نام بازو', exclusive: false },
    { name: 'set_my_description', result: 'bool', bale: 'setMyDescription', cat: 'bot', args: 'description', desc: 'تنظیم متن خوش‌آمدگویی یا حذف آن با رشته خالی', exclusive: false },
    { name: 'get_my_description', result: 'BotDescription', bale: 'getMyDescription', cat: 'bot', args: '', desc: 'دریافت متن خوش‌آمدگویی', exclusive: false },
    { name: 'set_my_short_description', result: 'bool', bale: 'setMyShortDescription', cat: 'bot', args: 'short_description', desc: 'تنظیم توضیحات کوتاه پروفایل', exclusive: false },
    { name: 'get_my_short_description', result: 'BotShortDescription', bale: 'getMyShortDescription', cat: 'bot', args: '', desc: 'دریافت توضیحات کوتاه پروفایل', exclusive: false },
    { name: 'set_my_profile_photo', result: 'bool', bale: 'setMyProfilePhoto', cat: 'bot', args: 'photo', desc: 'بارگذاری عکس جدید با Path یا InputFile', exclusive: false },
    { name: 'remove_my_profile_photo', result: 'bool', bale: 'removeMyProfilePhoto', cat: 'bot', args: '', desc: 'حذف تصویر پروفایل بازو', exclusive: false },
    { name: 'send_sticker', result: 'Message', bale: 'sendSticker', cat: 'stickers', args: 'chat_id, sticker', desc: 'ارسال استیکر با شناسه یا فایل', exclusive: false },
    { name: 'refund_transaction', result: 'Refund', bale: 'refundTransaction', cat: 'payments', args: 'user_id, transaction_id, *, amount=None', desc: 'برگشت وجه به ریال، با صفر یا بدون مبلغ کل وجه برگشت می‌خورد', exclusive: false },
    { name: 'refund_star_payment', result: 'bool', bale: 'refundStarPayment', cat: 'payments', args: 'user_id, telegram_payment_charge_id', desc: 'برگشت کامل پرداخت با شناسه رسید', exclusive: false },
    { name: 'get_wallet_transactions', result: 'WalletTransactions', bale: 'getWalletTransactions', cat: 'payments', args: 'provider_token, *, page_number=None, page_size=None, from_date=None, to_date=None', desc: 'گردش حساب با بازه زمانی به میلی‌ثانیه', exclusive: false },
    { name: 'get_wallet_balance', result: 'WalletBalance', bale: 'getWalletBalance', cat: 'payments', args: 'provider_token', desc: 'دریافت موجودی ریالی و تنظیمات تسویه', exclusive: false },
    { name: 'settlement', result: 'Settlement', bale: 'settlement', cat: 'payments', args: 'provider_token, request_id', desc: 'ثبت درخواست تسویه با UUID یکتا، نتیجه را پیگیری کنید', exclusive: false },
    { name: 'inquire_settlement', result: 'SettlementStatus', bale: 'inquireSettlement', cat: 'payments', args: 'provider_token, request_id', desc: 'پیگیری تسویه با همان UUID', exclusive: false },
    { name: 'set_daily_cashout', result: 'DailyCashout', bale: 'setDailyCashout', cat: 'payments', args: 'provider_token, enabled', desc: 'تغییر تسویه خودکار برای کل کیف پول تجاری', exclusive: false },
    { name: 'ask_review', result: 'bool', bale: 'askReview', cat: 'exclusive', args: 'user_id, delay_seconds', desc: 'نمایش فرم رضایت‌سنجی و امتیازدهی بازو به کاربر در پیام‌رسان بله', exclusive: true },
    { name: 'inquire_transaction', result: 'Transaction', bale: 'inquireTransaction', cat: 'exclusive', args: 'transaction_id', desc: 'استعلام وضعیت لحظه‌ای تراکنش کیف‌پول بله (از جمله refunded و partially_refunded)', exclusive: true },
    { name: 'send_invoice', result: 'Message', bale: 'sendInvoice', cat: 'payments', args: 'chat_id, title, description, payload, provider_token, prices, *, photo_url=None, reply_to_message_id=None, message_thread_id=None', desc: 'ارسال فاکتور پرداخت مستقیم از طریق کیف‌پول بله به ریال', exclusive: false },
    { name: 'create_invoice_link', result: 'str', bale: 'createInvoiceLink', cat: 'payments', args: 'title, description, payload, provider_token, prices', desc: 'ایجاد لینک پرداخت مستقیم فاکتور برای استفاده در وب و مینی‌اپ‌ها', exclusive: false },
    { name: 'answer_pre_checkout_query', result: 'bool', bale: 'answerPreCheckoutQuery', cat: 'payments', args: 'pre_checkout_query_id, ok, *, error_message=None', desc: 'پاسخ به تاییدیه پیش از تراکنش کیف‌پول (مهلت پاسخ حداکثر ۱۰ ثانیه)', exclusive: false },

    { name: 'send_message', result: 'Message', bale: 'sendMessage', cat: 'messages', args: 'chat_id, text, *, reply_to_message_id=None, reply_markup=None, message_thread_id=None', desc: 'ارسال پیام متنی با پشتیبانی کامل از مارک‌داون بله و کیبوردها', exclusive: false },
    { name: 'forward_message', result: 'Message', bale: 'forwardMessage', cat: 'messages', args: 'chat_id, from_chat_id, message_id', desc: 'بازارسال (فوروارد) پیام به گفتگوی دیگر با ارجاع به منبع اصلی', exclusive: false },
    { name: 'copy_message', result: 'MessageId', bale: 'copyMessage', cat: 'messages', args: 'chat_id, from_chat_id, message_id', desc: 'کپی کردن پیام بدون لینک و ارجاع به پیام فرستنده اصلی', exclusive: false },
    { name: 'edit_message_text', result: 'Message | bool', bale: 'editMessageText', cat: 'messages', args: 'chat_id, message_id, text, *, reply_markup=None', desc: 'ویرایش متن پیام ارسال شده توسط بازو (تا ۴۰۹۶ کاراکتر)', exclusive: false },
    { name: 'edit_message_caption', result: 'Message | bool', bale: 'editMessageCaption', cat: 'messages', args: 'chat_id, message_id, *, caption=None, reply_markup=None', desc: 'ویرایش زیرنویس پیام‌های چندرسانه‌ای', exclusive: false },
    { name: 'edit_message_reply_markup', result: 'Message | bool', bale: 'editMessageReplyMarkup', cat: 'messages', args: 'chat_id, message_id, *, reply_markup=None', desc: 'تغییر یا حذف کیبورد شیشه‌ای پیام بدون ویرایش محتوا', exclusive: false },
    { name: 'delete_message', result: 'bool', bale: 'deleteMessage', cat: 'messages', args: 'chat_id, message_id', desc: 'حذف یک پیام مشخص از گفتگوی دوطرفه، گروه یا کانال', exclusive: false },
    { name: 'answer_callback_query', result: 'bool', bale: 'answerCallbackQuery', cat: 'messages', args: 'callback_query_id, *, text=None, show_alert=None', desc: 'پاسخ به کلیک کاربر روی دکمه‌های شیشه‌ای (Inline)', exclusive: false },

    { name: 'send_photo', result: 'Message', bale: 'sendPhoto', cat: 'media', args: 'chat_id, photo, *, caption=None, reply_to_message_id=None, reply_markup=None, from_chat_id=None, message_thread_id=None', desc: 'ارسال تصویر از طریق فایل محلی، آدرس URL، بایت‌ها یا file_id', exclusive: false },
    { name: 'send_document', result: 'Message', bale: 'sendDocument', cat: 'media', args: 'chat_id, document, *, caption=None, reply_to_message_id=None, reply_markup=None, message_thread_id=None', desc: 'ارسال اسناد، PDF، فشرده و فایل‌های عمومی تا سقف ۵۰ مگابایت', exclusive: false },
    { name: 'send_audio', result: 'Message', bale: 'sendAudio', cat: 'media', args: 'chat_id, audio, *, caption=None, reply_to_message_id=None, reply_markup=None, message_thread_id=None', desc: 'ارسال فایل صوتی و موسیقی با فرمت MP3 یا M4A تا سقف ۵۰ مگابایت', exclusive: false },
    { name: 'send_video', result: 'Message', bale: 'sendVideo', cat: 'media', args: 'chat_id, video, *, caption=None, reply_to_message_id=None, reply_markup=None, message_thread_id=None', desc: 'ارسال ویدیوی استاندارد MP4 / MPEG4 با قابلیت پخش درون برنامه‌ای', exclusive: false },
    { name: 'send_animation', result: 'Message', bale: 'sendAnimation', cat: 'media', args: 'chat_id, animation, *, caption=None, reply_to_message_id=None, reply_markup=None, message_thread_id=None', desc: 'ارسال فایل گیف متحرک یا ویدیوی H.264 بی‌صدا', exclusive: false },
    { name: 'send_voice', result: 'Message', bale: 'sendVoice', cat: 'media', args: 'chat_id, voice, *, caption=None, reply_to_message_id=None, reply_markup=None, message_thread_id=None', desc: 'ارسال ویس و پیام صوتی ضبط‌شده در فرمت OGG/Opus', exclusive: false },
    { name: 'send_media_group', result: 'list[Message]', bale: 'sendMediaGroup', cat: 'media', args: 'chat_id, media, *, reply_to_message_id=None', desc: 'ارسال آلبوم تصویری و ویدیویی چندتایی (آپلود خودکار فایل‌های محلی)', exclusive: false },
    { name: 'send_location', result: 'Message', bale: 'sendLocation', cat: 'media', args: 'chat_id, latitude, longitude, *, horizontal_accuracy=None, reply_to_message_id=None, reply_markup=None', desc: 'ارسال مختصات جغرافیایی و نقطه روی نقشه', exclusive: false },
    { name: 'send_contact', result: 'Message', bale: 'sendContact', cat: 'media', args: 'chat_id, phone_number, first_name, *, last_name=None, reply_to_message_id=None, reply_markup=None', desc: 'ارسال کارت مخاطب شامل شماره تلفن و نام', exclusive: false },
    { name: 'get_file', result: 'File', bale: 'getFile', cat: 'media', args: 'file_id', desc: 'دریافت مسیر دانلود فایل و حجم آن (لینک یک ساعت معتبر است)', exclusive: false },

    { name: 'get_me', result: 'User', bale: 'getMe', cat: 'chat', args: '', desc: 'تست اعتبار توکن و دریافت شناسه و نام کاربری بازو', exclusive: false },
    { name: 'get_chat', result: 'ChatFullInfo', bale: 'getChat', cat: 'chat', args: 'chat_id', desc: 'دریافت مشخصات کامل گفتگو، کانال یا گروه', exclusive: false },
    { name: 'send_chat_action', result: 'bool', bale: 'sendChatAction', cat: 'chat', args: 'chat_id, action', desc: 'نمایش وضعیت در حال تایپ، ارسال تصویر یا ارسال صوت برای کاربر', exclusive: false },
    { name: 'ban_chat_member', result: 'bool', bale: 'banChatMember', cat: 'chat', args: 'chat_id, user_id', desc: 'اخراج و مسدود کردن کاربر در گروه یا کانال', exclusive: false },
    { name: 'unban_chat_member', result: 'bool', bale: 'unbanChatMember', cat: 'chat', args: 'chat_id, user_id, *, only_if_banned=None', desc: 'رفع مسدودیت کاربر مسدود شده در گروه یا کانال', exclusive: false },
    { name: 'promote_chat_member', result: 'bool', bale: 'promoteChatMember', cat: 'chat', args: 'chat_id, user_id, *, can_change_info=None, can_post_messages=None, can_edit_messages=None, can_delete_messages=None, can_manage_video_chats=None, can_invite_users=None, can_restrict_members=None', desc: 'ارتقای کاربر به مدیر با تعیین دقیق سطوح دسترسی', exclusive: false },
    { name: 'get_chat_administrators', result: 'list[ChatMember]', bale: 'getChatAdministrators', cat: 'chat', args: 'chat_id', desc: 'دریافت فهرست تمام مدیران گروه یا کانال', exclusive: false },
    { name: 'get_chat_member', result: 'ChatMember', bale: 'getChatMember', cat: 'chat', args: 'chat_id, user_id', desc: 'دریافت وضعیت و دسترسی‌های یک عضو خاص در گفتگو', exclusive: false },
    { name: 'get_chat_members_count', result: 'int', bale: 'getChatMembersCount', cat: 'chat', args: 'chat_id', desc: 'دریافت تعداد کل اعضای گروه یا دنبال‌کنندگان کانال', exclusive: false },
    { name: 'leave_chat', result: 'bool', bale: 'leaveChat', cat: 'chat', args: 'chat_id', desc: 'خروج رسمی بازو از گروه یا کانال', exclusive: false },
    { name: 'pin_chat_message', result: 'bool', bale: 'pinChatMessage', cat: 'chat', args: 'chat_id, message_id', desc: 'سنجاق (پین) کردن یک پیام مهم در بالای گفتگو', exclusive: false },
    { name: 'unpin_chat_message', result: 'bool', bale: 'unpinChatMessage', cat: 'chat', args: 'chat_id, message_id', desc: 'حذف یک پیام از حالت پین', exclusive: false },
    { name: 'unpin_all_chat_messages', result: 'bool', bale: 'unpinAllChatMessages', cat: 'chat', args: 'chat_id', desc: 'حذف تمامی پیام‌های سنجاق شده در گفتگو', exclusive: false },
    { name: 'set_chat_title', result: 'bool', bale: 'setChatTitle', cat: 'chat', args: 'chat_id, title', desc: 'تغییر عنوان گروه یا کانال توسط بازوی مدیر', exclusive: false },
    { name: 'set_chat_description', result: 'bool', bale: 'setChatDescription', cat: 'chat', args: 'chat_id, description', desc: 'تغییر متن بیو و توضیحات گروه یا کانال', exclusive: false },
    { name: 'delete_chat_photo', result: 'bool', bale: 'deleteChatPhoto', cat: 'chat', args: 'chat_id', desc: 'حذف تصویر پروفایل گروه یا کانال', exclusive: false },
    { name: 'create_chat_invite_link', result: 'Any', bale: 'createChatInviteLink', cat: 'chat', args: 'chat_id', desc: 'ایجاد لینک عضویت جدید برای گروه یا کانال', exclusive: false },
    { name: 'revoke_chat_invite_link', result: 'Any', bale: 'revokeChatInviteLink', cat: 'chat', args: 'chat_id, invite_link', desc: 'باطل کردن لینک عضویت قدیمی و جایگزینی با لینک نو', exclusive: false },
    { name: 'export_chat_invite_link', result: 'Any', bale: 'exportChatInviteLink', cat: 'chat', args: 'chat_id', desc: 'ساخت لینک جدید و ابطال لینک قبلی', exclusive: false },

    { name: 'get_updates', result: 'list[Update]', bale: 'getUpdates', cat: 'updates', args: '*, offset=None, limit=None, timeout=None', desc: 'دریافت لیست آپدیت‌ها در حالت دریافت دستی و Long Polling', exclusive: false },
    { name: 'set_webhook', result: 'bool', bale: 'setWebhook', cat: 'updates', args: 'url', desc: 'تنظیم آدرس HTTPS وب‌هوک برای ارسال آنی رویدادها', exclusive: false },
    { name: 'delete_webhook', result: 'bool', bale: 'deleteWebhook', cat: 'updates', args: '', desc: 'حذف وب‌هوک و بازگشت به حالت Polling', exclusive: false },
    { name: 'get_webhook_info', result: 'WebhookInfo', bale: 'getWebhookInfo', cat: 'updates', args: '', desc: 'مشاهده آدرس فعلی وب‌هوک', exclusive: false },

    { name: 'upload_sticker_file', result: 'File', bale: 'uploadStickerFile', cat: 'stickers', args: 'user_id, sticker', desc: 'آپلود فایل استیکر روی سرور جهت ساخت استیکرست', exclusive: false },
    { name: 'create_new_sticker_set', result: 'bool', bale: 'createNewStickerSet', cat: 'stickers', args: 'user_id, name, title, sticker', desc: 'ساخت بسته‌ی استیکر جدید برای بازو', exclusive: false },
    { name: 'add_sticker_to_set', result: 'bool', bale: 'addStickerToSet', cat: 'stickers', args: 'user_id, name, sticker', desc: 'افزودن استیکر جدید به بسته‌ی موجود', exclusive: false },
  ];

  // 2. Scroll Progress Bar & Back to Top Button
  const progressBar = document.getElementById('scrollProgressBar');
  const backToTopBtn = document.getElementById('backToTopBtn');

  // Activate sections from cached document positions. Only resize/layout changes
  // invalidate the cache; a scroll frame never measures every section.
  const sections = [...document.querySelectorAll('.doc-section')];
  let offsets = [], range = 1, scheduled = false, previous = null;
  function paintScroll() {
    scheduled = false;
    const y = window.scrollY;
    progressBar.style.transform = `scaleX(${Math.min(1, Math.max(0, y / range))})`;
    backToTopBtn.classList.toggle('visible', y > 350);
    let active = '';
    for (const [top, id] of offsets) {
      if (top > y + 130) break;
      active = id;
    }
    if (active === previous) return;
    previous = active;
    sidebarLinks.forEach(link => {
      const current = link.hash === '#' + active;
      link.classList.toggle('active', current);
      if (current) link.setAttribute('aria-current', 'location');
      else link.removeAttribute('aria-current');
    });
  }
  function scheduleScroll() {
    if (!scheduled) {
      scheduled = true;
      requestAnimationFrame(paintScroll);
    }
  }
  function measurePage() {
    const y = window.scrollY;
    offsets = sections.map(el => [el.getBoundingClientRect().top + y, el.id]);
    range = Math.max(1, document.documentElement.scrollHeight - innerHeight);
    scheduleScroll();
  }
  window.addEventListener('scroll', scheduleScroll, {passive: true});
  window.addEventListener('resize', measurePage);
  const sizes = new ResizeObserver(measurePage);
  sizes.observe(document.body);
  sections.forEach(section => sizes.observe(section));

  if (backToTopBtn) {
    backToTopBtn.addEventListener('click', () => {
      window.scrollTo({ top: 0, behavior: 'auto' });
    });
  }

  // 3. Global Toast Notification
  const toast = document.getElementById('toast');
  function showToast(message) {
    if (!toast) return;
    toast.querySelector('.toast-text').textContent = message;
    toast.classList.add('show');
    setTimeout(() => {
      toast.classList.remove('show');
    }, 2500);
  }

  // 4. Global Copy To Clipboard
  function copyText(text, btnElement, successMsg = 'کپی شد!') {
    if (!navigator.clipboard) return showToast('کپی خودکار ممکن نیست. متن را انتخاب کنید.');
    if (btnElement?.classList.contains('copied')) return;
    navigator.clipboard.writeText(text).then(() => {
      showToast(successMsg);
      if (btnElement) {
        const origHtml = btnElement.innerHTML;
        btnElement.classList.add('copied');
        btnElement.innerHTML = `
          <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><polyline points="20 6 9 17 4 12"></polyline></svg>
          <span>کپی شد</span>
        `;
        setTimeout(() => {
          btnElement.innerHTML = origHtml;
          btnElement.classList.remove('copied');
        }, 1800);
      }
    }).catch(() => showToast('مرورگر اجازهٔ کپی نداد.'));
  }

  const copyInstallBtn = document.getElementById('copyInstallBtn');
  if (copyInstallBtn) {
    copyInstallBtn.addEventListener('click', () => {
      copyText('pip install baleRobot', copyInstallBtn, 'دستور نصب کپی شد!');
    });
  }

  document.querySelectorAll('.copy-code-btn').forEach(btn => {
    btn.addEventListener('click', () => {
      const container = btn.closest('.code-container');
      const activePre = container.querySelector('.code-panel:not([style*="display: none"]) pre') || container.querySelector('pre');
      if (activePre) {
        copyText(activePre.innerText.trim(), btn, 'کد کپی شد!');
      }
    });
  });

  // 5. Code Mode Switcher (Sync / Async)
  let currentMode = 'async';
  try {
    if (localStorage.getItem('baleRobot_code_mode') === 'sync') currentMode = 'sync';
  } catch { /* Storage is optional. */ }

  function applyCodeMode(mode) {
    currentMode = mode;
    try { localStorage.setItem('baleRobot_code_mode', mode); } catch { /* Private mode. */ }

    document.querySelectorAll('.mode-btn').forEach(btn => {
      btn.classList.toggle('active', btn.dataset.mode === mode);
    });

    document.querySelectorAll('.code-container').forEach(container => {
      const tabs = container.querySelectorAll('.code-tab-btn');
      tabs.forEach(tab => {
        tab.classList.toggle('active', tab.dataset.mode === mode);
      });

      const panels = container.querySelectorAll('.code-panel');
      panels.forEach(panel => {
        if (panel.dataset.mode) {
          panel.style.display = (panel.dataset.mode === mode) ? 'block' : 'none';
        }
      });
    });
  }

  document.querySelectorAll('.mode-btn').forEach(btn => {
    btn.addEventListener('click', () => applyCodeMode(btn.dataset.mode));
  });

  document.querySelectorAll('.code-tab-btn').forEach(tab => {
    tab.addEventListener('click', () => applyCodeMode(tab.dataset.mode));
  });

  applyCodeMode(currentMode);

  // 6. Interactive Bale Phone Simulator
  const simKbBtns = document.querySelectorAll('.sim-kb-btn');
  const simPopup = document.getElementById('simPopupLayer');
  const simPopupTitle = document.getElementById('simPopupTitle');
  const simPopupDesc = document.getElementById('simPopupDesc');
  const simStarsRow = document.getElementById('simStarsRow');
  const simCloseBtn = document.getElementById('simClosePopupBtn');
  const simChatArea = document.getElementById('simChatArea');

  if (simKbBtns && simPopup) {
    simKbBtns.forEach(btn => {
      btn.addEventListener('click', () => {
        const action = btn.dataset.action;

        if (action === 'invoice') {
          simPopupTitle.textContent = 'فاکتور پرداخت کیف‌پول بله';
          simPopupDesc.innerHTML = 'اشتراک یک‌ماهه<br><strong style="color:var(--bale-green-bright); font-size:1.1rem;">۲۵۰٬۰۰۰ ریال</strong>';
          simStarsRow.style.display = 'none';
          simCloseBtn.textContent = 'بستن فاکتور';
          simPopup.classList.add('visible');
        } else if (action === 'review') {
          simPopupTitle.textContent = 'امتیاز به فروشگاه';
          simPopupDesc.textContent = 'این فرم فقط برای نمایش است.';
          simStarsRow.style.display = 'flex';
          simCloseBtn.textContent = 'بستن پیش‌نمایش';
          simPopup.classList.add('visible');
        } else if (action === 'products') {

          appendSimMessage('اشتراک یک‌ماهه، ۲۵۰٬۰۰۰ ریال');
        }
      });
    });

    if (simCloseBtn) {
      simCloseBtn.addEventListener('click', () => {
        simPopup.classList.remove('visible');

      });
    }
  }

  function appendSimMessage(text) {
    if (!simChatArea) return;
    simChatArea.querySelector('.sim-response')?.remove();
    const msg = document.createElement('div');
    msg.className = 'sim-msg-bubble sim-response';
    msg.style.alignSelf = 'flex-end';
    msg.style.background = '#0a2218';
    msg.style.borderColor = 'rgba(0,194,102,0.4)';
    msg.innerHTML = `<div>${text}</div><div class="sim-msg-time">الان</div>`;
    simChatArea.appendChild(msg);
    simChatArea.scrollTop = simChatArea.scrollHeight;
  }

  // 7. Methods Reference Table (Desktop) & Card List (Mobile)
  const tableBody = document.getElementById('methodsTableBody');

  const countIndicator = document.getElementById('apiCountIndicator');
  const apiSearchInput = document.getElementById('apiSearchInput');
  const filterChips = document.querySelectorAll('.filter-chip');

  let activeCategory = 'all';
  let searchQuery = '';

  const normalize = value => value.toLowerCase().replace(/ي/g, 'ی').replace(/ك/g, 'ک').trim();
  const entries = API_METHODS.map(item => ({
    ...item, keywords: normalize([item.name, item.bale, item.desc, item.args, item.result].join(' '))
  }));
  // A single table changes layout via CSS. Filtering preserves nodes and links.
  tableBody.innerHTML = entries.map(item => `
    <tr>
      <td class="method-name-cell"><code>${item.name}</code></td>
      <td class="method-link"><a href="https://docs.bale.ai/#${item.bale.toLowerCase()}">${item.bale}</a></td>
      <td class="method-type"><span class="method-badge ${item.exclusive ? 'bale-exclusive' : 'standard'}">${item.exclusive ? 'اختصاصی بله' : 'استاندارد'}</span></td>
      <td class="method-details">${item.desc}<div class="method-signature" dir="ltr">${item.name}(${item.args}) → ${item.result}</div></td>
    </tr>`).join('');
  const rows = [...tableBody.rows];
  function renderMethods() {
    const q = normalize(searchQuery);
    let count = 0;
    entries.forEach((item, index) => {
      const category = activeCategory === 'all' || item.cat === activeCategory ||
        (activeCategory === 'exclusive' && item.exclusive);
      const show = category && item.keywords.includes(q);
      if (show) count++;
      if (rows[index].hidden === show) rows[index].hidden = !show;
    });
    countIndicator.textContent = `نمایش ${count} از ${entries.length} متد`;
    document.getElementById('noMethods').hidden = count !== 0;
  }
  function selectCategory(category) {
    activeCategory = category;
    filterChips.forEach(c => {
      const isActive = c.dataset.cat === category;
      c.classList.toggle('active', isActive);
      c.setAttribute('aria-pressed', String(isActive));
    });
    renderMethods();
  }
  filterChips.forEach(chip => chip.addEventListener('click', () => selectCategory(chip.dataset.cat)));
  apiSearchInput.addEventListener('input', () => {
    searchQuery = apiSearchInput.value;
    renderMethods();
  });
  selectCategory('all');

  // 8. Mobile Sidebar Open / Close & Backdrop
  const mobileToggle = document.getElementById('mobileMenuToggle');
  const sidebar = document.getElementById('sidebar');
  const sidebarBackdrop = document.getElementById('mobileSidebarBackdrop');
  const sidebarCloseBtn = document.getElementById('mobileSidebarCloseBtn');
  const sidebarLinks = document.querySelectorAll('.sidebar-link');

  const narrow = matchMedia('(max-width: 1024px)');
  function openMobileMenu() {
    sidebar.inert = false;
    mobileToggle.setAttribute('aria-expanded', 'true');
    sidebarCloseBtn.focus({preventScroll: true});
    if (sidebar) sidebar.classList.add('mobile-open');
    if (sidebarBackdrop) sidebarBackdrop.classList.add('active');
    document.body.style.overflow = 'hidden';
  }

  function closeMobileMenu() {
    sidebar.inert = narrow.matches;
    mobileToggle.setAttribute('aria-expanded', 'false');
    if (sidebar) sidebar.classList.remove('mobile-open');
    if (sidebarBackdrop) sidebarBackdrop.classList.remove('active');
    document.body.style.overflow = '';
  }

  narrow.addEventListener('change', closeMobileMenu);
  closeMobileMenu();
  if (mobileToggle) mobileToggle.addEventListener('click', openMobileMenu);
  if (sidebarBackdrop) sidebarBackdrop.addEventListener('click', closeMobileMenu);
  if (sidebarCloseBtn) sidebarCloseBtn.addEventListener('click', closeMobileMenu);

  sidebarLinks.forEach(link => {
    link.addEventListener('click', () => {
      if (window.innerWidth <= 1024) {
        closeMobileMenu();
      }
    });
  });

  // 9. Global Search Modal (Ctrl+K or /)
  const searchModal = document.getElementById('searchModal');
  const openSearchBtn = document.getElementById('openSearchBtn');
  const modalSearchInput = document.getElementById('modalSearchInput');
  const modalSearchResults = document.getElementById('modalSearchResults');

  let selected = -1;
  let previousFocus;
  function openModal() {
    if (searchModal.classList.contains('open')) return;
    previousFocus = document.activeElement;
    if (sidebar.classList.contains('mobile-open')) closeMobileMenu();
    searchModal.inert = false;
    if (!searchModal) return;
    searchModal.classList.add('open');
    if (modalSearchInput) {
      modalSearchInput.value = '';
      modalSearchInput.focus();
      renderModalResults('');
    }
  }

  function closeModal() {
    if (!searchModal) return;
    searchModal.classList.remove('open');
    searchModal.inert = true;
    previousFocus?.focus({preventScroll:true});
  }

  if (openSearchBtn) openSearchBtn.addEventListener('click', openModal);

  if (searchModal) {
    searchModal.addEventListener('click', (e) => {
      if (e.target === searchModal) closeModal();
    });
  }

  document.addEventListener('keydown', (e) => {
    if (searchModal.classList.contains('open') && ['ArrowDown','ArrowUp','Enter','Tab'].includes(e.key)) {
      e.preventDefault();
      const items = [...modalSearchResults.querySelectorAll('.search-result-item')];
      if (!items.length) return;
      if (e.key === 'Enter') return items[Math.max(selected, 0)].click();
      const backwards = e.key === 'ArrowUp' || e.shiftKey;
      selected = selected < 0 ? (backwards ? items.length - 1 : 0) :
        (selected + (backwards ? -1 : 1) + items.length) % items.length;
      items.forEach((el,i) => el.classList.toggle('focused', i === selected));
      items[selected].scrollIntoView({block:'nearest',behavior:'instant'});
      return;
    }
    if (e.key === 'Escape' && sidebar.classList.contains('mobile-open')) {
      closeMobileMenu();
      mobileToggle.focus();
      return;
    }
    if ((e.ctrlKey || e.metaKey) && e.key === 'k') {
      e.preventDefault();
      openModal();
    } else if (e.key === '/' && document.activeElement.tagName !== 'INPUT' && document.activeElement.tagName !== 'TEXTAREA') {
      e.preventDefault();
      openModal();
    } else if (e.key === 'Escape' && searchModal && searchModal.classList.contains('open')) {
      closeModal();
    }
  });

  const DOC_SECTIONS = [
    { title: 'مقایسهٔ baleRobot، Bauson، Balethon و Baleropy', href: 'comparison.html', cat: 'مقایسه' },
    { title: 'انتخاب موتور HTTPX و aiohttp', href: '#backend', cat: 'اتصال' },
    { title: 'نصب و راه‌اندازی کتابخانه', href: '#installation', cat: 'راهنما' },
    { title: 'شروع سریع همگام و ناهمگام (Quickstart)', href: '#quickstart', cat: 'شروع' },
    { title: 'دریافت آپدیت‌ها با Long Polling', href: '#long-polling', cat: 'دریافت' },
    { title: 'پیاده‌سازی وب‌هوک با FastAPI', href: '#webhook', cat: 'وب‌هوک' },
    { title: 'ارسال تصویر، ویدیو، سند و آلبوم', href: '#media', cat: 'رسانه' },
    { title: 'قواعد مارک‌داون بله و یادداشت آنی (Inline Note)', href: '#formatting', cat: 'قالب‌بندی' },
    { title: 'کیبوردهای شیشه‌ای و دکمه‌های معمولی', href: '#keyboards', cat: 'دکمه‌ها' },
    { title: 'پرداخت کیف‌پول بله (فاکتور و استعلام)', href: '#payments', cat: 'کیف‌پول' },
    { title: 'امتیاز به فروشگاه', href: '#ask-review', cat: 'اختصاصی بله' },
    { title: 'مینی‌اپ‌ها و اعتبارسنجی initData سمت سرور', href: '#miniapp', cat: 'مینی‌اپ' },
    { title: 'مدیریت اعضا، گروه‌ها و کانال‌ها', href: '#chats', cat: 'مدیریت' },
    { title: 'API کسب‌وکاری برای ارسال انبوه پیام', href: '#business', cat: 'کسب‌وکار' },
    { title: 'مدیریت خطاهای هوشمند و تلاش مجدد خودکار', href: '#errors', cat: 'خطاها' },
    { title: 'Bot، Context، فیلتر، middleware، FSM، Redis، SQLite، سفیر، Safir، WebhookApp، لینک و دکمه', href: '#framework', cat: 'نسخه ۰٫۳' },
    { title: 'Router، فرمان‌ها، موضوع‌ها و کیف پول', href: '#routing', cat: 'راهنما' },
    { title: 'مرجع کامل تمامی ۷۲ متد کلاینت', href: '#api-reference', cat: 'مرجع API' },
  ];

  function renderModalResults(query) {
    if (!modalSearchResults) return;
    selected = -1;
    const q = normalize(query);

    const matchedSections = DOC_SECTIONS.filter(s => !q || s.title.toLowerCase().includes(q) || s.cat.toLowerCase().includes(q));
    const matchedMethods = entries.filter(m => !q || m.keywords.includes(q))
      .sort((a,b) => Number(b.name === q || b.bale.toLowerCase() === q) -
                     Number(a.name === q || a.bale.toLowerCase() === q));

    let html = '';
    const exact = matchedMethods.some(m => m.name === q || m.bale.toLowerCase() === q);

    if (!exact && matchedSections.length > 0) {
      html += '<div style="font-size:0.75rem; color:var(--text-dim); padding:6px 10px; font-weight:700;">بخش‌های مستندات</div>';
      html += matchedSections.slice(0, 5).map(s => `
        <div class="search-result-item" data-href="${s.href}">
          <span class="result-title">${s.title}</span>
          <span class="result-category">${s.cat}</span>
        </div>
      `).join('');
    }

    if (matchedMethods.length > 0) {
      html += '<div style="font-size:0.75rem; color:var(--text-dim); padding:6px 10px; font-weight:700; margin-top:8px;">متدهای API بله</div>';
      html += matchedMethods.slice(0, 8).map(m => `
        <div class="search-result-item" data-href="#api-reference" data-method="${m.name}">
          <div>
            <span class="result-title" style="font-family:var(--font-mono); color:var(--bale-cyan);">${m.name}</span>
            <span style="font-size:0.78rem; color:var(--text-muted); margin-right:8px;">${m.desc}</span>
          </div>
          <span class="result-category">${m.exclusive ? 'اختصاصی بله' : m.bale}</span>
        </div>
      `).join('');
    }

    if (!html) {
      html = '<div style="text-align:center; padding:30px; color:var(--text-dim);">نتیجه‌ای یافت نشد.</div>';
    }

    modalSearchResults.innerHTML = html;

    modalSearchResults.querySelectorAll('.search-result-item').forEach(item => {
      item.addEventListener('click', () => {
        const href = item.dataset.href;
        const method = item.dataset.method;
        closeModal();

        if (method && apiSearchInput) {
          apiSearchInput.value = method;
          searchQuery = method;
          selectCategory('all');
        }
        if (href === 'comparison.html') return window.location.assign(href);
        if (href) {
          window.location.hash = href;
          document.querySelector(href)?.scrollIntoView({behavior: 'instant'});
        }
      });
    });
  }

  if (modalSearchInput) {
    modalSearchInput.addEventListener('input', (e) => renderModalResults(e.target.value));
  }

  measurePage();
  if (window.Prism) {
    const highlight = new IntersectionObserver(entries => {
      for (const entry of entries) {
        if (!entry.isIntersecting) continue;
        highlight.unobserve(entry.target);
        Prism.highlightElement(entry.target);
      }
    }, {rootMargin: '320px'});
    document.querySelectorAll('pre code[class*="language-"]').forEach(el => highlight.observe(el));
  }

  const sidebarSearchInput = document.getElementById('sidebarSearchInput');
  if (sidebarSearchInput) {
    sidebarSearchInput.addEventListener('input', (e) => {
      const val = e.target.value.toLowerCase().trim();
      sidebarLinks.forEach(link => {
        const text = link.textContent.toLowerCase();
        link.style.display = (!val || text.includes(val)) ? 'flex' : 'none';
      });
    });
  }
});
