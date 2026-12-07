label splashscreen:
    if not skip_splashscreen:
        show splash lilac with Dissolve(0.5)
        pause 2.0

    return

label start:
    scene image Solid("#000000")

    $ characters_roster = CharacterRooster()
    $ chapter_manager = ChapterManager()
    $ var_tracker = VarTracker()
    $ side_conversations = SideConversationManager()

    $ set_game_id()

    $ characters_roster.add_character("none", "None", "none", None)
    $ characters_roster.add_character("eileen", "Eileen", "e", "eileen")
    $ characters_roster.add_character("skylar", "Skylar", "s", "skylar")
    $ characters_roster.add_character("takashi", "Takashi", "t", "takashi")
    $ characters_roster.add_character("roger", "Roger", "r", "roger")
    $ characters_roster.add_character("dominique", "Dominique", "d", "dominique")

    $ chapter_manager.load_chapter("ch_01", "chapter_01")
    $ chapter_manager.load_chapter("ch_02", "chapter_02")
    $ chapter_manager.load_chapter("ch_03", "chapter_03")
    $ chapter_manager.load_chapter("ch_04", "chapter_04")
    $ chapter_manager.load_chapter("ch_05", "chapter_05")
    $ chapter_manager.set_chapter("ch_01")

    if config_fl["starting_money"]:
        $ money = config_fl["starting_money"]
    if config_fl["set_class_room_id"]:
        $ persistent.room_id = config_fl["set_class_room_id"]
        $ set_room_id(last_room_id="")

    $ side_conversations.load()

    $ telemetry.init()
    $ telemetry.setup()
    #$ persistent.trophy_shelf.check_unlock(founder_level)

    play music "music/ost002.mp3" fadein 1.5
    scene bg bedroom
    # print renpy.display.core.scene_lists().get_all_displayables()

    jump event_intro

label week_event:
    if config_fl["daily_money_use"]:
        $ money -= config_fl["daily_money_use"]
    else:
        $ money -= 50
        
    if money < 0:
        $ money = 0

    $ _event = chapter_manager.get_event()
    $ event_code = _event.id
    $ event_name = _event.title
    $ choice_hover_on = True

    if _event.bg:
        scene expression "bg " + _event.bg with dissolve

    if _event.character.sprite:
        pass#show expression _event.character.sprite at center

    if _event.has_multiple_descriptions:
        while not _event.seeing_last_description:
            _event.get_speaker "[_event.description]"

    menu:
        _event.get_speaker "[_event.last_description]"

        "[_event.yes_caption]||y" if _event.is_yes:
            $ _event.yes

        "[_event.no_caption]||n" if _event.is_no:
            $ _event.no

    $ choice_hover_on = False

    if _event.choice_have_description:
        while not _event.seeing_choice_last_description:
            _event.get_speaker "[_event.choice_description]" #_event.character.get_character_object

    jump checkpoint

label checkpoint:
    # scene bg bedroom
    $ event_code = ""

    if productivity <= 0:
        if money <= 1000:
            $ renpy.unlink_save("custom")
            $ telemetry.end("No Productivity")
            $ persistent.leaderboard.append([ datetime.date.today(), founder_name, total_days, founder_score ])
            $ renpy.set_return_stack("")
            $ skip_splashscreen = True

            $ send_end_game_data()

            call screen startup_review(current_bg)
            call screen sprint_review(current_bg)

            $ quick_menu = False
            call screen credits

            play sound "sfx/fx012.wav"
            n normal "Game over.\nYour Startup Productivity level has dropped below zero.\nYou survived [total_days] days."

            return
        else:
            call screen warn_msg("Fed up and miserable, you decide in desperation to book an emergency entrepreneurial retreat to get back on track. It helps a lot, but at a significant cost ($1000).", title="Burn Out", width=700, height=0, hide_anyway=False, show_button="Pay $1000")

            $ no_of_times_died += 1
            $ variable("money", -1000)
            $ variable("productivity", 50)

            n normal "That was a very enlightening retreat and you feel renewed."

    elif energy <= 0:
        if money <= 1000:
            $ renpy.unlink_save("custom")
            $ telemetry.end("No Energy")
            $ persistent.leaderboard.append([ datetime.date.today(), founder_name, total_days, founder_score ])
            $ renpy.set_return_stack("")
            $ skip_splashscreen = True

            $ send_end_game_data()

            call screen startup_review(current_bg)
            call screen sprint_review(current_bg)

            $ quick_menu = False
            call screen credits

            play sound "sfx/fx012.wav"
            n normal "Game over.\nYour Energy level has dropped below zero.\nYou survived [total_days] days."

            return
        else:
            call screen warn_msg("Fed up and miserable, you decide in desperation to book an emergency entrepreneurial retreat to get back on track. It helps a lot, but at a significant cost ($1000).", title="Burn Out", width=700, height=0, hide_anyway=False, show_button="Pay $1000")

            $ no_of_times_died += 1
            $ variable("money", -1000)
            $ variable("energy", 50)

            n normal "That was a very enlightening retreat and you feel renewed."

    elif morale <= 0:
        if money <= 1000:
            $ renpy.unlink_save("custom")
            $ telemetry.end("No Mindfulness")
            $ persistent.leaderboard.append([ datetime.date.today(), founder_name, total_days, founder_score ])
            $ renpy.set_return_stack("")
            $ skip_splashscreen = True

            $ send_end_game_data()

            call screen startup_review(current_bg)
            call screen sprint_review(current_bg)

            $ quick_menu = False
            call screen credits

            play sound "sfx/fx012.wav"
            n normal "Game over.\nYour Mindfulness level has dropped below zero.\nYou survived [total_days] days."

            return
        else:
            call screen warn_msg("Fed up and miserable, you decide in desperation to book an emergency entrepreneurial retreat to get back on track. It helps a lot, but at a significant cost ($1000).", title="Burn Out", width=700, height=0, hide_anyway=False, show_button="Pay $1000")

            $ no_of_times_died += 1
            $ variable("money", -1000)
            $ variable("morale", 50)

            n normal "That was a very enlightening retreat and you feel renewed."

    elif money <= 0:
        $ renpy.unlink_save("custom")
        $ telemetry.end("No Cashflow")
        $ persistent.leaderboard.append([ datetime.date.today(), founder_name, total_days, founder_score ])
        $ renpy.set_return_stack("")
        $ skip_splashscreen = True

        $ send_end_game_data()

        call screen startup_review(current_bg)
        call screen sprint_review(current_bg)

        $ quick_menu = False
        call screen credits

        play sound "sfx/fx012.wav"
        n normal "Game over. You have run out of savings.\nYou survived [total_days] days."

        return

    if turn_no and not (turn_no % 7):

        play music "music/ost002.mp3" fadein 1.5
        play week_sound "sfx/fx003.wav"
        n normal "Congratulations [founder_name].\nYou have survived [total_days] days as a founder."

        $ founder_score = (productivity + energy + morale + money + (total_days * founder_level)) * founder_level
        $ total_founder_score += founder_score
        $ level_up = False
        $ last_founder_level = founder_level
        $ week += 1
        $ week_event_bucket_type = set()
        $ check["money"] = ""
        $ is_telemetry_allowed = False

        $ telemetry.collect()
        $ telemetry.sync()
        $ money_manager.add_weekly_earning()

        if config.developer:
            $ store.dev_option__event_play.append("New Week")

        call screen startup_review(current_bg)
        call screen sprint_review(current_bg)

        # If we have seen the achievement button once, mark it so that the flashing doesn't happen again
        if persistent.trophy_shelf.show_trophy_icon:
            $ persistent.trophy_shelf.unseen = False

        $ _max_fl = max(FOUNDER_INDEX)
        while founder_level < _max_fl and total_founder_score > FOUNDER_INDEX[founder_level][1]:
            $ founder_level += 1
            $ level_up = True

        $ renpy.save("custom")
        play week_sound "sfx/fx004.wav"
        play music "music/ost002.mp3" fadein 1.5

        #call screen level_up(current_bg)
        if energy < 30 and morale < 30 and productivity < 30 and money < 1500:
            n normal "Wow, things are almost spinning out of control. You need to take a step back and start focusing on what's really important in your startup and your life."
            n normal "Try and eliminate all other distractions."

        elif energy < 30 and productivity < 30 and money < 1500:
            n normal "Wow, things are almost spinning out of control. You need to take a step back and start focusing on what's really important in your startup and your life."
            n normal "Try and eliminate all other distractions."

        elif productivity < 30 and morale < 30 and money < 1500:
            n normal "Wow, things are almost spinning out of control. You need to take a step back and start focusing on what's really important in your startup and your life."
            n normal "Try and eliminate all other distractions."

        elif energy < 30 and productivity < 30 and morale < 30:
            n normal "Wow, things are almost spinning out of control. You need to take a step back and start focusing on what's really important in your startup and your life."
            n normal "Try and eliminate all other distractions."

        elif energy < 30 and productivity < 30:
            n normal "Being a founder demands vision and momentum, you need to start being ruthless with your focus. But you also need to pro-actively manage your energy."

        elif energy < 30 and morale < 30:
            n normal "Being a founder is physically tough and mentally exhausting, you need to proactively manage your energy and be mindful of your mental well-being."

        elif energy < 30 and money < 1500:
            n normal "Being a founder is physically tough and financially draining, you need to proactively manage your energy and strike a balance between investing in your dreams and being frugal with your cash reserves."

        elif morale < 30 and productivity < 30:
            n normal "Being a founder demands vision and momentum, you need to start being ruthless with your focus. But you also need to pro-actively manage your mental wellbeing."

        elif morale < 30 and money < 1500:
            n normal "Being a founder is mentally exhausting and financially draining, you need to be mindful of your mental well-being and strike a balance between investing in your dreams and being frugal with your cash reserves."

        elif productivity < 30 and money < 1500:
            n normal "Being a founder demands vision and momentum, you need to start being ruthless with your focus. But even the most radical focus is worthless without enough cash reserves to fund yourself."

        elif productivity < 30:
            n normal "Being a founder demands vision and momentum, you need to start being ruthless with your focus."

        elif energy < 30:
            n normal "Being a founder is physically tough, you need to proactively manage your energy."

        elif morale < 30:
            n normal "Being a founder is mentally exhausting, you need to be mindful of your mental well-being."

        elif money < 1500:
            n normal "Being a founder is financially draining, you need to strike a balance between investing in your dreams and being frugal with your cash reserves."

        else:
            n normal "Congratulations, things are going great. But don't get complacent, founder life is a constant tension between taking care of your business and taking care of yourself."

    if SIDE_CONVERSATION:
        $ side_conversations.find_and_play_event()

    if energy > 0 and morale > 0:
        $ turn_no += 1
        $ total_days = ((current_chapter-1) * CHAPTER_DAY_COUNT) + turn_no
        $ current_bg = "bg " + BACKGROUNDS[min(max(founder_level - 1, 0), len(BACKGROUNDS) - 1)]

        #scene expression current_bg with dissolve

        if turn_no <= 28:
            jump week_event
        else:
            jump chapter_finale

label chapter_finale:
    $ next_chapter()

    if config.developer:
        $ dev_option__event_play = []

    if current_chapter == 2:
        jump chapter_one_finale
    elif current_chapter == 3:
        jump chapter_two_finale
    elif current_chapter == 4:
        jump chapter_three_finale
    elif current_chapter == 5:
        jump chapter_four_finale
    elif current_chapter == 6:
        jump chapter_five_finale

label chapter_one_finale:
    $ event_code = "chapter_01_99"

    "You've finally finished your first month with [startup_name]. It ended up being much harder than you thought."
    menu:
        "As the calendar flips into February, you feel proud. You're really making your dreams happen. In fact, you feel like..."

        "You're doing well":
            $ variable("productivity", 0)
            $ variable("energy", 0)
            $ variable("morale", 20)

        "You could do better":
            $ variable("productivity", 20)
            $ variable("energy", 0)
            $ variable("morale", -20)

    "The next month is here, and it's ready for what you can do with it."

    call screen founder_map
    $ event_code = "chapter_02_00"

    "It's the second full month of pursuing your dreams, and you've had a terrible realization: you aren't making nearly enough money to be able to quit your job."
    "But what can you do? While you're still working your full-time job, there's only so much time you can put into this venture."
    "At least you have a safety net. If you'd quit your job and jumped into this first thing, you'd be feeling the burn."
    "It's disappointing, but you have to work harder to make this viable."

    menu:
        "Money is the priority for this month.":
            pass

    jump checkpoint

label chapter_two_finale:
    call screen founder_map
    $ event_code = "chapter_03_00"

    "You've finally proven to Skylar that you are, in fact, capable of achieving your dreams, but the measures you had to take to do it leave you dissatisfied."
    "You didn't start out on this journey just to wind up working on other people's dreams, after all."
    "You wanted to be your own boss, not gain sixty. But how are you supposed to bide time between now and when your work is finished?"
    "As you're mulling this and checking your inbox, you notice another e-mail from Dominique."

    "Dear [founder_name],"
    "I'm writing again because divine intervention has enabled me to be in your area at the end of the month, on the 28th. If you are available, I would like to meet."
    "Pitch me your venture. Tell me your plans. Let me know the progress you have made. Then, we can see whether I can be of use to you."
    "Best,\nDominique Martel"

    "Before you give yourself too much time to think, you reply and accept. But you can't help asking: why are you doing this? The answer comes almost immediately."
    "Because part of the reason I chose to chase my success was to help others when they chased their own."

    menu:
        "The 28th? That gives you a whole month to prepare your pitch.":
            pass

    jump checkpoint

label chapter_three_finale:
    if characters_roster.store["none"].affection < 10:
        $ renpy.unlink_save("custom")
        $ telemetry.end("Game Over at Chapter 03")
        $ persistent.leaderboard.append([ datetime.date.today(), founder_name, total_days, founder_score ])
        $ renpy.set_return_stack("")

        $ send_end_game_data()

        n "Oh dear! Your personal relationships are in tatters, and without the moral support of those closest to you, the grind becomes unbearable. You give up this misery-generating enterprise and try to get your old job back."

        call screen startup_review(current_bg)
        call screen sprint_review(current_bg)

        play sound "sfx/fx012.wav"
        n normal "Game over.\nYou survived [total_days] days."

        return

    call screen founder_map
    $ event_code = "chapter_04_00"
    $ characters_roster.store["none"].affection = 0

    "[founder_name],\nI'm very excited to move forward with you on this. A few things to note:"
    "There is an event coming up in two months. I think it would be prudent to release your product to correspond with that event, as that should help gain it a lot of publicity."
    "I know that's likely a much faster timeline than you were hoping for, but trust me on this."
    "On the first of the next month, we will release the product to beta-testers, who will give us valuable feedback."
    "Thus, this month should be spent ensuring the product works as well as we can get it."
    "I'm having my team look over your project and will send back our notes."
    "It will be a lot to handle, but fixing what they find will go a long way to making a lasting impression on the beta-testers."
    "Take some rest now while you can. You'll need it.\nDominique"

    menu:
        "That sounds... ominous.":
            $ variable("energy", 20)
            $ variable("morale", 20)

            "You take some time off, trying to have the most relaxing day possible."
            "You're deeply grateful you did."

    jump checkpoint

label chapter_four_finale:
    $ event_code = "chapter_04_99"
    #show dominique at center

    "On the last day, just in the nick of time, you have everything finalized and ready for the beta."
    "You've been working so furiously hard you haven't even had time to process the fact that tomorrow, real live people will be seeing what you've poured your heart and soul into over the past few months."
    "In fact, you're now too exhausted to even be worried."
    "Later that night, when you're explaining this to Dominique, he smiles."

    d "That was exactly the point. Trust me, you'll thank me later."
    "You crawl into bed. Tomorrow, things change for good."

    call screen founder_map
    $ event_code = "chapter_05_00"

    "The first responses from beta-testers start coming in - and your heart sinks. The feedback is, at best, lukewarm. It looks like you're going to have a lot to do if you want to have this product ready to ship in a month."

    menu:
        "Better get to it!":
            $ variable("productivity", 20)
            $ variable("energy", 20)
            $ variable("morale", 20)

    jump checkpoint

label chapter_five_finale:
    $ event_code = "chapter_05_99"
    $ telemetry.end("Game finished")
    $ persistent.leaderboard.append([ datetime.date.today(), founder_name, total_days, founder_score ])
    $ skip_splashscreen = True
    #show dominique at center

    $ send_end_game_data()

    scene the end:
        xalign 0.5
        yalign 0.5

    n normal "Congratulations! You have endured a long and difficult journey. Your baby venture is now starting to mature. With greater scale will come further challenges, but these too may be overcome."
    n normal "For now, this episode has reached its conclusion. Congratulations, once again!"
 
    call screen credits

    return
