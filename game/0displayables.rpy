init python:

    class SuperBar():

        def __init__(self, base, inc, dec, var, **kwargs):
            self.base = base
            self.inc = inc
            self.dec = dec
            self.var = var
            self.properties = kwargs

            self.last_st = 0
            self.last_value = getattr(store, var)
            self.delta = 0
            self.review_step = 0
            self.sound_played = False

        def displayable(self, st):
            current = getattr(store, self.var)
            if self.var in choice_effects:
                change = choice_effects[self.var]
            elif self.var == "morale" and "mindfulness" in choice_effects:
                change = choice_effects["mindfulness"]
            else:
                change = 0

            # Check to see if the variable value has changed
            if current != self.last_value:
                self.delta += self.last_value - current
                self.review_step = self.delta / 30.0

            # If the variable value decreased
            if self.delta > 0.001:
                d = self.dec
                v = current + self.delta
                self.delta -= self.review_step

            # If the variable value increased
            elif self.delta < -0.001:
                d = self.inc
                v = self.last_value + self.delta
                self.delta -= self.review_step
            else:
                d = self.base
                v = current
                self.delta = 0
                self.review_step = 0

            self.last_value = current
            v = int(v)
            bar_alt = "{}: {} of 100".format("Mindfulness" if self.var == "morale" else self.var.capitalize(), v)

            if self.delta or current <= 10:
                if not self.sound_played and current <= 10:
                    self.sound_played = True
                    renpy.sound.play("sfx/fx007.wav")

                if config.developer:
                    return Fixed(
                            At(
                                Bar(value=v, range=100, left_bar=Solid(d), right_bar=Color(d).shade(0.75), alt=bar_alt, **self.properties), flash),
                                Text("{:,}/{:,}".format(v, 100), color="#ffffff", size=28, xalign=0.18),
                            xfit=True, yfit=True)
                else:
                    return At(Bar(value=v, range=100, left_bar=Solid(d), right_bar=Color(d).shade(0.75), alt=bar_alt, **self.properties), flash)
            else:
                self.sound_played = False

                if config.developer:
                    return Fixed(
                            bar_overlay(value=v, base=self.base, inc=self.inc, dec=self.dec, properties=self.properties, change=change, alt=bar_alt),
                            Text("{:,}/{:,}".format(v, 100), color="#ffffff", size=28, xalign=0.18),
                            xfit=True, yfit=True)
                else:
                    return bar_overlay(value=v, base=self.base, inc=self.inc, dec=self.dec, properties=self.properties, change=change, alt=bar_alt)

    class ReviewB():

        def __init__(self):
            self.founder_level = last_founder_level
            self.founder_status = "founder_status"
            self.colour = "#00ff00"

            self.updated_fl = False
            self.bar_update_anim = 2

            # The current Founder Score of player
            self.total_founder_score = 0

            # The old Founder Score of player
            self.founder_score = 0

            # The step by which the bar should update
            self.review_step = 0

            # Th value of the bar
            self.bar_value = 0

            # The range of the bar
            self.bar_range = 1

            self.bar_normalise = 0
            self.show_achivement_popup = False

        def valuation(self, st, limit):
            header = "Startup Valuation: "

            if store.current_sprint > 0:
                tag = "{color=#00ff00}$"
                symbol = "(+$"
                end_tag = "){/color}"

            elif store.current_sprint == 0:
                tag = "$"
                symbol = "(+$"
                end_tag = ")"

            else:
                tag = "{color=#ff0000}$"
                symbol = "(-$"
                end_tag = "){/color}"

            return Text(tag + "{:,}".format(store.money) + symbol + "{:,}".format(store.current_sprint) + end_tag, color="#000000", size=28)

        def fl(self, st, limit):
            # If enough time had not passed, don't show the text
            if st < limit:
                return Text("")

            if self.updated_fl:
                return Text("{color=#00ff00}" + str(self.founder_level) + "{/color}", size=28)
            else:
                return Text(str(last_founder_level), color="#000000", size=28)

        def force_update(self):
            if self.show_achivement_popup:
                if self.founder_level < max(FOUNDER_INDEX):
                    self.founder_level += 1
                self.check_ach()
                self.show_achivement_popup = False

        def check_ach(self):
            # Check if there is an achievement associated with the level.
            # If yes, unlock the achievement and show the notification.
            unlocked_ach = persistent.trophy_shelf.check_unlock(self.founder_level)
            if unlocked_ach:
                renpy.show_screen("achievement_notify", title=unlocked_ach)
                renpy.restart_interaction()

        def bar(self, st, limit):
            # Wait for 'st' time before starting to update the bar
            if st < limit:
                return Bar(range=FOUNDER_INDEX[self.founder_level][1], value=store.total_founder_score - store.founder_score, height=20)

            # If the current Founder Score and stored Founder score don't match, update them before continuing
            if self.total_founder_score != store.total_founder_score:
                self.total_founder_score = store.total_founder_score

                # Find the Founder Score player had before this sprint
                self.founder_score = store.total_founder_score - store.founder_score

                # Set the Bar range to the current Founder Level milestone
                self.bar_range = FOUNDER_INDEX[self.founder_level][1]
                self.bar_value = self.founder_score

                if self.founder_score + store.founder_score >= self.bar_range:
                    self.show_achivement_popup = True

                self.review_step = store.founder_score / (self.bar_update_anim * 20)
                renpy.sound.play("sfx/fx010.wav", channel="bar_sound", loop=True)

            # If the bar is full, check to see if we can update the bar to a new one
            max_level = max(FOUNDER_INDEX)
            if self.bar_value >= self.bar_range and self.founder_level < max_level:
                self.updated_fl = True
                self.founder_level += 1
                self.bar_range = FOUNDER_INDEX[self.founder_level][1]
                renpy.sound.play("sfx/fx011.wav")

                self.check_ach()

            # Update the bar
            if self.founder_score < self.total_founder_score:
                self.bar_value += self.review_step
                self.founder_score += self.review_step

            if self.founder_score > self.total_founder_score:
                self.founder_score = self.total_founder_score
                self.bar_value = self.founder_score - self.bar_normalise

                renpy.sound.stop(channel="bar_sound")

            if self.updated_fl:
                status = "Founder Status: {color=#00ff00}" + FOUNDER_INDEX[self.founder_level][0] + "{/color}"
            else:
                status = "Founder Status: " + FOUNDER_INDEX[self.founder_level][0]

            bar_d = Bar(range=self.bar_range, value=self.bar_value, height=10)
            if self.updated_fl:
                text_fl = At(HBox(Text("Founder Level: ", font="fonts/Dyslexie_Bold_159164.ttf", color="#000000", xalign=0.0, size=28), Text("{color=#00e500}" + "{:,}".format(self.founder_level) + "{/color}", font="fonts/Dyslexie_Italic_159164.ttf", color="#000000", xalign=1.0, size=28), xsize=600, xalign=0.5), flash)
                text_fs = At(HBox(Text("Founder Status: ", font="fonts/Dyslexie_Bold_159164.ttf", color="#000000", xalign=0.0, size=28), Text("{color=#00e500}" + FOUNDER_INDEX[self.founder_level][0] + "{/color}", font="fonts/Dyslexie_Italic_159164.ttf", color="#000000", xalign=1.0, size=28), xsize=600, xalign=0.5), flash)
            else:
                text_fl = HBox(Text("Founder Level: ", font="fonts/Dyslexie_Bold_159164.ttf", color="#000000", xalign=0.0, size=28), Text("{color=#000000}" + "{:,}".format(self.founder_level) + "{/color}", font="fonts/Dyslexie_Italic_159164.ttf", color="#000000", xalign=1.0, size=28), xsize=600, xalign=0.5)
                text_fs = HBox(Text("Founder Status: ", font="fonts/Dyslexie_Bold_159164.ttf", color="#000000", xalign=0.0, size=28), Text("{color=#000000}" + FOUNDER_INDEX[self.founder_level][0] + "{/color}", font="fonts/Dyslexie_Italic_159164.ttf", color="#000000", xalign=1.0, size=28), xsize=600, xalign=0.5)

            return VBox(Fixed(bar_d, Text("{:,}/{:,}".format(int(self.bar_value), self.bar_range), xalign=0.5, ypos=8, size=28), xfit=True, yfit=True), text_fl, text_fs, spacing=12)

    def dynamic_bar(st, at, bar):
        return bar.displayable(st), 0.1

    def dynamic_review(st, at, d, limit):
        return d(st, limit), 0.05

    def bar_overlay(value, base, inc, dec, properties, change=0, alt=None):
        if not change or not persistent.give_hints:
            return Bar(value=value, range=100, left_bar=Solid(base), right_bar=Color(base).shade(0.75), alt=alt, **properties)

        if change > 0:
            value_2 = value + change
            if value_2 > 100:
                x_size = int(((100 - value) * 0.01) * properties["xysize"][0])
            else:
                x_size = int((change * 0.01) * properties["xysize"][0])
            x_pos = int(((value) / 100.0 ) * properties["xysize"][0])

            box = At(Solid(Color(inc).shade(0.75), xsize=x_size, ysize=properties["xysize"][1], xpos=x_pos), flash_fast)
            bar = Bar(value=value, range=100, left_bar=Solid(base), right_bar=Color(base).shade(0.75), alt=alt, **properties)

        else:
            x_size = int((change * 0.01) * properties["xysize"][0]) * -1

            value_2 = value + change
            if value_2 < 0:
                value_2 = 0
            x_pos = int(((value_2) / 100.0 ) * properties["xysize"][0])

            bar = Bar(value=value, range=100, left_bar=Solid(base), right_bar=Color(base).shade(0.75), alt=alt, **properties)
            box = At(Solid(Color(dec).shade(0.75), xsize=x_size, ysize=properties["xysize"][1], xpos=x_pos), flash_fast)

        return Fixed(bar, box, xfit=True, yfit=True)
