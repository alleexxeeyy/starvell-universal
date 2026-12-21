import asyncio
from threading import Lock

from aiogram import Router
from aiogram.types import CallbackQuery
from aiogram.fsm.context import FSMContext

from data import Data, SYSTEM_DATA

from .. import templates as templ
from .. import callback_datas as calls
from ..helpful import answer_callback, notify, throw_float_message, do_auth, sv_call, get_svbot, safe_error


router = Router()
_menu_lock = Lock()


def _toggle_section(chat_id: int, name: str) -> bool:
    with _menu_lock:
        sections = Data.get("menu_sections", SYSTEM_DATA)
        if not isinstance(sections, dict):
            return False
        key = str(chat_id)
        current = sections.get(key)
        collapsed = set(current) if isinstance(current, list) and all(isinstance(s, str) for s in current) else set()
        collapsed ^= {name}
        if collapsed:
            sections[key] = sorted(collapsed)
        else:
            sections.pop(key, None)
        Data.set("menu_sections", sections, SYSTEM_DATA)
        return Data.get("menu_sections", SYSTEM_DATA) == sections


@router.callback_query(calls.MenuSection.filter())
async def callback_menu_section(callback: CallbackQuery, callback_data: calls.MenuSection):
    if callback_data.name not in templ.MENU_SECTIONS or not hasattr(callback.message, "edit_reply_markup"):
        return await answer_callback(callback.bot, callback)

    chat_id = callback.message.chat.id
    if not await asyncio.to_thread(_toggle_section, chat_id, callback_data.name):
        return await notify(callback, "❌ Не удалось сохранить вид меню, попробуйте ещё раз", alert=True)

    try:
        await callback.message.edit_reply_markup(reply_markup=templ.menu_kb(chat_id))
    except Exception:
        pass # старое сообщение уже нельзя изменить, вид сохранён для следующего открытия
    await answer_callback(callback.bot, callback)


@router.callback_query(calls.MenuNavigation.filter())
async def callback_menu_navigation(callback: CallbackQuery, callback_data: calls.MenuNavigation, state: FSMContext):
    await state.set_state(None)
    to = callback_data.to

    if to == "default":
        await throw_float_message(
            state, callback.message, templ.menu_text(), templ.menu_kb(callback.message.chat.id), callback
        )
    elif to == "logs":
        await throw_float_message(
            state, callback.message, templ.logs_text(), templ.logs_kb(), callback
        )
    elif to == "updates":
        await throw_float_message(
            state, callback.message, templ.updates_text(), templ.updates_kb(), callback
        )
    elif to == "configs":
        await throw_float_message(
            state, callback.message, templ.configs_text(), templ.configs_kb(), callback
        )

    elif to == "auth":
        await throw_float_message(
            state, callback.message, templ.auth_text(), templ.auth_kb(), callback
        )
    elif to == "conn":
        await throw_float_message(
            state, callback.message, templ.conn_text(), templ.conn_kb(), callback
        )
    elif to == "notifications":
        await throw_float_message(
            state, callback.message, templ.notifications_text(), templ.notifications_kb(), callback
        )
    elif to == "other":
        await throw_float_message(
            state, callback.message, templ.other_text(), templ.other_kb(), callback
        )

    elif to == "complete":
        await throw_float_message(
            state, callback.message, templ.complete_text(), templ.complete_kb(), callback
        )
    elif to == "bump":
        data = await state.get_data()
        await throw_float_message(
            state, callback.message, templ.bump_text(), templ.bump_kb(data.get("bump_last_page", 0)), callback
        )
    elif to == "profile":
        try:
            svbot = get_svbot()
            profile = await sv_call(svbot.account.refresh())
        except Exception as e:
            return await throw_float_message(
                state, callback.message, templ.profile_float_text(f"❌ Не удалось получить профиль: {safe_error(e)}"),
                templ.back_kb(calls.MenuNavigation(to="default").pack()), callback
            )
        await throw_float_message(
            state, callback.message, templ.profile_text(profile), templ.profile_kb(), callback
        )

@router.callback_query(calls.PlaceholdersNavigation.filter())
async def callback_placeholders_navigation(callback: CallbackQuery, callback_data: calls.PlaceholdersNavigation, state: FSMContext):
    await state.set_state(None)
    
    to = callback_data.to
    by = callback_data.by

    data = await state.get_data()
    last_page = data.get("last_page", 0)
    
    await throw_float_message(
        state, callback.message, templ.plholders_text(to), templ.plholders_kb(to, by, last_page), callback
    )


@router.callback_query(calls.StatsNavigation.filter())
async def callback_stats_navigation(callback: CallbackQuery, callback_data: calls.StatsNavigation, state: FSMContext):
    await state.set_state(None)
    to = callback_data.to
    
    if to == "day":
        await throw_float_message(
            state, callback.message, templ.stats_day_text(), templ.stats_day_kb(), callback
        )
    elif to == "week":
        await throw_float_message(
            state, callback.message, templ.stats_week_text(), templ.stats_week_kb(), callback
        )
    elif to == "month":
        await throw_float_message(
            state, callback.message, templ.stats_month_text(), templ.stats_month_kb(), callback
        )
    elif to == "all":
        await throw_float_message(
            state, callback.message, templ.stats_all_text(), templ.stats_all_kb(), callback
        )