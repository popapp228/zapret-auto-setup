# Zapret Auto Setup 🚀

Автоматический установщик **zapret-discord-youtube** для Windows с современным GUI, плавной RGB-подсветкой и автоматическим выбором лучшей стратегии обхода блокировок.

![Windows](https://img.shields.io/badge/Windows-10%2F11-0078D6?style=for-the-badge&logo=windows&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)

---

## 📥 Скачать

<p align="center">
  <a href="https://github.com/popapp228/zapret-auto-setup/releases/tag/v1.0">
    <img src="https://img.shields.io/badge/⬇_СКАЧАТЬ_ZapretAutoSetup.exe-v1.0-2ea44f?style=for-the-badge&logo=windows&logoColor=white" alt="Download ZapretAutoSetup">
  </a>
</p>

---

## ✨ Что умеет

- 📦 **Автоматически скачивает** последнюю версию `zapret-discord-youtube` с GitHub
- ⚙️ **Сразу применяет настройки** без ручного прокликивания меню `service.bat`:
  - Game Filter (TCP + UDP, порты 1024–65535)
  - IPSet Filter в режим `any`
  - Auto-Update Check: enabled
  - YouTube WS: `ws-disorder`
- 🧪 **Прогоняет тест стратегий** (`utils\test zapret.ps1`) без всплывающих окон PowerShell и сам выбирает лучший `.bat`
- 🎯 **Резервный выбор** `general (ALT11).bat`, если тест не смог определить лидера
- 🔄 **Обновляет списки**: `ipset-all.txt` и `hosts`
- 📂 **Вшитые пользовательские списки**:
  - `list-general-user.txt`
  - `list-exclude-user.txt`
- 🖥️ **Красивый GUI** с прогресс-баром, логом в реальном времени и плавной RGB-подсветкой фона
- 🎨 **Два окна установщика**:
  1. Загрузка + кнопка **«Продолжить»**
  2. Финал: галочка **«Запустить Zapret»** и кнопка **«Готово»**
- 🖱️ **Создаёт ярлык `Zapret.lnk`** на рабочем столе
- 🚀 **Добавляет в автозагрузку** задачу `Zapret_Autostart`
- 📝 **Логирование всех шагов** в `setup_log.txt` и `test_output.txt`

---

## 🚀 Быстрый старт

1. Нажми кнопку **«СКАЧАТЬ ZapretAutoSetup.exe»** выше или скачай файл из раздела [Releases](https://github.com/popapp228/zapret-auto-setup/releases/tag/v1.0).
2. Запусти **`ZapretAutoSetup.exe`** от имени администратора.
3. Дождись завершения установки → нажми **«Продолжить»**.
4. На финальном экране оставь галочку **«Запустить Zapret»** и нажми **«Готово»**.

Готово! Ярлык **Zapret** появится на рабочем столе, а zapret будет запускаться автоматически при входе в систему.

---

## 🎨 GUI

- Тёмная тема, плавный RGB-градиент в основном фоне первого окна
- Скруглённые кнопки с hover-эффектом
- Живой лог установки
- Подпись **by: popapp228**
- Кнопки **Telegram канал** и **мой юз!** — открываются в Telegram (если запущен) или в браузере

---

## 🔗 Ссылки

- **Telegram канал:** [@popapp228](https://t.me/popapp228)
- **Telegram юзер:** [@popapp228_steam](https://t.me/popapp228_steam)
- **Оригинальный zapret-discord-youtube:** [Flowseal/zapret-discord-youtube](https://github.com/Flowseal/zapret-discord-youtube)

---

## 👤 Автор

**by: popapp228**

---

## ⚠️ Примечание

Программа использует [Flowseal/zapret-discord-youtube](https://github.com/Flowseal/zapret-discord-youtube) и распространяется в ознакомительных целях. Используйте на свой страх и риск.
