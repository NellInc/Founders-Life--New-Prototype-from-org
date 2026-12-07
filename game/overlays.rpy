screen hud():
    frame:
        xsize 1920
        ysize 160

        background Solid("#ffffff")

        text "Days as Founder: {0:02d}".format(total_days) style "hud_text" xalign 0.02 yalign 0.15
        text "[event_name]" style "hud_text" xalign 0.02 yalign 0.9

        vbox:
            xalign 0.5
            yalign 0.5
            spacing 8

            hbox:
                xalign 0.5
                yalign 0.5

                spacing 7

                add "gui/hud/productivity.png" yalign 0.5 xoffset -44
                add DynamicDisplayable(dynamic_bar, productivity_bar)
            hbox:
                xalign 0.5
                yalign 0.5

                spacing 7

                add "gui/hud/energy.png" yalign 0.5 xoffset -44
                add DynamicDisplayable(dynamic_bar, energy_bar)

            hbox:
                xalign 0.5
                yalign 0.5
                spacing 7

                add "gui/hud/morale.png" yalign 0.5 xoffset -44
                add DynamicDisplayable(dynamic_bar, morale_bar)

        $ heart_type = show_affection()
        if heart_type:
            add "images/intro/heart_[heart_type].png" xalign 0.76 yalign 0.5:
                zoom 0.75

        hbox:
            xalign 0.98
            yalign 0.15

            text "Savings: " style "hud_text"
            if check["money"]:
                text check["money"] style "hud_text" at flash

            elif "money" in choice_effects:
                if choice_effects["money"] > 0:
                    text "[CURRENCY]{:,}".format(money + choice_effects["money"]) style "hud_text" color "#00ff00" at flash
                else:
                    text "[CURRENCY]{:,}".format(money + choice_effects["money"]) style "hud_text" color "#ff0000" at flash
                    
            else:
                text "[CURRENCY]{:,}".format(money) style "hud_text"

        if config.developer:
            textbutton _("Event Play Order") action Show("event_play_list") xalign 0.98 yalign 0.9

screen founder_map():
    add "bg review"
    add Solid("#00000050")

    vbox:
        xalign 0.90
        ypos 100
        spacing 5

        text "Founder Score: {:,}".format(total_founder_score) size 60 color "#559fdd" outlines [ (absolute(2), "#fff", absolute(0), absolute(0)) ] xalign 1.0
        text "Days as Founder: {}".format(total_days) size 60 color "#559fdd" outlines [ (absolute(2), "#fff", absolute(0), absolute(0)) ] xalign 1.0

    vbox:
        xalign 0.05
        ypos 100
        spacing 5

        text "[founder_name]" size 60 color "#559fdd" outlines [ (absolute(2), "#fff", absolute(0), absolute(0)) ] text_align 1.0
        text "[startup_name]" size 60 color "#559fdd" outlines [ (absolute(2), "#fff", absolute(0), absolute(0)) ] text_align 1.0

    hbox:
        xalign 0.5
        yalign 0.5

        for i in range(1, 6):
            if i < current_chapter:
                add Fixed(Circle(100, "#00ff00"), Text(str(i), color="#ffffff", size=52, xalign=0.5, yalign=0.5), xsize=200, ysize=200)
            elif i == current_chapter:
                add Fixed(Circle(100, "#ffff00"), Text(str(i), color="#ffffff", size=52, xalign=0.5, yalign=0.5), xsize=200, ysize=200) at flash
            else:
                add Fixed(Circle(100, "#dfdfdf"), Text(str(i), color="#ffffff", size=52, xalign=0.5, yalign=0.5), xsize=200, ysize=200)

            if i != 5:
                if i >= current_chapter:
                    add Solid("#00a1ff", xysize=(200, 10)) yalign 0.5
                else:
                    add Solid("#00ff00", xysize=(200, 10)) yalign 0.5

    fixed:
        xalign 0.5
        ypos 360

        use fl_window("err_msg", "EPISODE " + str(current_chapter), colour="#559fdd", width=600, height=100, show_button="Let's go!", underlay=False):
            vbox:
                xalign 0.5
                yalign 0.5

                text EPISODE_NAMES[current_chapter-1] color "#000000" size 30

screen character_intro():
    default character_list = ["skylar", "takashi", "roger"]
    add Solid("#00000050")

    text "See who else plays a role on the journey"  size 52 color "#559fdd" font "fonts/Dyslexie_Bold_159164.ttf" outlines [ (absolute(2), "#fff", absolute(0), absolute(0)) ] xalign 0.5 yalign 0.25

    hbox:
        xalign 0.5
        yalign 0.55
        spacing 40

        for i in character_list:
            button:
                xysize (308, 308)
                alt _("Meet [i!c]")

                idle_background Circle(radius=154, colour="#559fdd", internal_circle="#ffffff", internal_radius=138)
                hover_background Circle(radius=154, colour=Color("559fdd").tint(0.5), internal_circle="#ffffff", internal_radius=138)

                add AlphaMask("images/contacts/" + i + ".png", "gui/who_mask.png") xalign 0.5 yalign 0.5
                action Call(i + "_intro")

    textbutton _("Ok. Let's Start the Journey"):
        style "fl_button"

        action Jump("checkpoint")

        xalign 0.5
        yalign 0.85

screen character_intro_highlighted(highlight=""):
    default character_list = ["skylar", "takashi", "roger"]
    add Solid("#00000050")

    hbox:
        xalign 0.5
        yalign 0.55
        spacing 40

        for i in character_list:
            button:
                xysize (308, 308)
                alt _("Meet [i!c]")

                idle_background Circle(radius=154, colour="#559fdd", internal_circle="#ffffff", internal_radius=138)
                hover_background Circle(radius=154, colour=Color("559fdd").tint(0.5), internal_circle="#ffffff", internal_radius=138)
                selected_idle_background Circle(radius=154, colour=Color("559fdd").tint(0.5), internal_circle="#ffffff", internal_radius=138)

                selected highlight == i

                add AlphaMask("images/contacts/" + i + ".png", "gui/who_mask.png") xalign 0.5 yalign 0.5
                action NullAction()

screen choose_portrait():
    modal True
    default character_list = ["1", "2", "3", "4", "5", "6", "7"]

    add Solid("#00000050")
    text "Choose your profile picture."  size 60 color "#559fdd" font "fonts/Dyslexie_Bold_159164.ttf" outlines [ (absolute(2), "#fff", absolute(0), absolute(0)) ] xalign 0.5 yalign 0.05

    vbox:
        xalign 0.5
        yalign 0.5
        xsize 1352
        spacing 40

        hbox:
            xalign 0.5
            yalign 0.5
            spacing 40

            for i in character_list[0:4]:
                button:
                    xysize (308, 308)
                    alt _("Select portrait [i]")

                    idle_background Circle(radius=154, colour="#559fdd", internal_circle="#ffffff", internal_radius=138)
                    hover_background Circle(radius=154, colour=Color("559fdd").tint(0.5), internal_circle="#ffffff", internal_radius=138)

                    add AlphaMask("images/contacts/mc/" + i + ".png", "gui/who_mask.png") xalign 0.5 yalign 0.5
                    action SetVariable("founder_portrait", i), Return()

        hbox:
            xalign 0.5
            yalign 0.5
            spacing 40

            for i in character_list[4:]:
                button:
                    xysize (308, 308)
                    alt _("Select portrait [i]")

                    idle_background Circle(radius=154, colour="#559fdd", internal_circle="#ffffff", internal_radius=138)
                    hover_background Circle(radius=154, colour=Color("559fdd").tint(0.5), internal_circle="#ffffff", internal_radius=138)

                    add AlphaMask("images/contacts/mc/" + i + ".png", "gui/who_mask.png") xalign 0.5 yalign 0.5
                    action SetVariable("founder_portrait", i), Return()
