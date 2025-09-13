from tkinter import Tk, PhotoImage, Label, IntVar, Radiobutton, Button, Canvas, messagebox, Entry, END, Frame, Spinbox
from PIL import Image, ImageTk
import random
import time


def set_ball_strike_images():
    global loaded_strike_image, loaded_ball_image, strike_image, ball_image
    loaded_strike_image = PhotoImage(
        file=f"strike_labels/pixil-frame-{strikes}.png")
    loaded_ball_image = PhotoImage(
        file=f"ball_labels/pixil-frame-{4+balls}.png")
    strike_image = canvas.create_image(
        0, -15, anchor="nw", image=loaded_strike_image)
    ball_image = canvas.create_image(-12, -15 +
                                     29, anchor="nw", image=loaded_ball_image)


def move_bg(speed, current_img, previous_img, next_img):
    """"The function uses movement of mutiple instances of the same image to create 
    a moving background effect. When the current image moves out of string it moves to end of the "stack" """
    # Move all images left by same amount
    global paused, dead
    if not paused and not dead and not restart:
        for i in range(len(speed)):
            canvas.move(current_img[i], -speed[i], 0)
            canvas.move(previous_img[i], -speed[i], 0)
            canvas.move(next_img[i], -speed[i], 0)

            x1, y1, x2, y2 = canvas.bbox(previous_img[i])
            # If the image has completely moved out of the left side, reset to
            # the right
            if x2 <= 0:
                canvas.move(previous_img[i], bg_w * 2, 0)
                # Rotate image references to the left
                temp = previous_img[i]
                previous_img[i] = current_img[i]
                current_img[i] = next_img[i]
                next_img[i] = temp
    if not dead and not restart:
        DifficultyIncrease()
        window.after(
            bg_speed,
            move_bg,
            speed,
            current_img,
            previous_img,
            next_img)


def create_moving_background():
    """Creates a moving background when game loads"""
    global bg_img, loaded_bg_img
    loaded_bg_img = PhotoImage(file=f"backgrounds/nature_{bg_choice}/1.png")
    bg_img = canvas.create_image(0, 0, anchor="nw", image=loaded_bg_img)
    for i in range(len(next_img)):
        images_list.append([])
        images_list[-1].append(PhotoImage(
            file=f"backgrounds/nature_{bg_choice}/{i+2}.png"))
        images_list[-1].append(PhotoImage(
            file=f"backgrounds/nature_{bg_choice}/{i+2}.png"))
        images_list[-1].append(PhotoImage(
            file=f"backgrounds/nature_{bg_choice}/{i+2}.png"))

        current_img[i] = canvas.create_image(
            0, 0, anchor="nw", image=images_list[-1][0])
        previous_img[i] = canvas.create_image(
            bg_w, 0, anchor="nw", image=images_list[-1][1])
        next_img[i] = canvas.create_image(
            bg_w * 2, 0, anchor="nw", image=images_list[-1][2])
    move_bg([5, 10, 15], current_img, previous_img, next_img)


def boss_key(event):
    """ switches to an image of a harvard maths sheet when key 'b' is pressed. 
    Also pauses the game and hides any elements. When the key is presssed again, game reverts back to normal state"""
    global boss_key_pressed, boss_key_image, loaded_boss_key_image, paused, dead, restart

    if not boss_key_pressed:
        boss_key.overlay_frame = Frame(
            window,
            bg="white",
            width=window.winfo_width(),
            height=window.winfo_height())
        boss_key.overlay_frame.place(relx=0, rely=0, anchor="nw")

        boss_key_image = Label(
            boss_key.overlay_frame,
            image=loaded_boss_key_image,
            bg="white")
        boss_key_image.place(relx=0.5, rely=0.5, anchor="center")
        boss_key.overlay_frame.place(relx=0, rely=0, anchor="nw")
        if not paused and not dead and not restart:
            paused = not paused
    else:
        # Hide the boss key overlay and restore widgets
        boss_key.overlay_frame.place_forget()
        if not paused and not dead and not restart:
            paused = not paused
    boss_key_pressed = not boss_key_pressed


# animating and moving the baseball as well as detecting collisions

def do_flap(event):
    """controls the flap flag which corresponds to movement upwards when true. """
    global flap
    flap = not flap


def animate_baseball(frame, x, y):
    """a recursive function that will alternate between 5 different frames to 
    produce an illusion that the baseball is 'flapping' and if it is moving upwards"""
    global baseball, loaded_baseball_image, paused, flap
    if baseball is not None and not dead and not restart:
        check_touching_ground_or_ceiling()
    if not paused and not dead and not restart:
        if (crazy_mode or frame > 9):
            frame = 5
        if (not crazy_mode and frame > 4):  # loop back to original starting frame
            frame = 1
        loaded_baseball_image = Image.open(
            f"baseball/pixil-frame-{frame}.png").resize((70, 70), Image.Resampling.LANCZOS)
        if flap:
            loaded_baseball_image = loaded_baseball_image.rotate(
                30, expand=False)
            if crazy_mode or slow:
                y -= 36
            else:
                # amount to increase height by flappping is relative to the
                # speed of background/bats moving
                y -= 30 * (1 / (bg_speed / 40))
            flap = False
        else:
            loaded_baseball_image.rotate(270, expand=True)
        loaded_baseball_image = ImageTk.PhotoImage(loaded_baseball_image)
        baseball = canvas.create_image(
            x, y, anchor="nw", image=loaded_baseball_image)
        if crazy_mode or slow:
            y += 10
        else:
            y += 10 * (1 / (bg_speed / 40))
        frame += 1
    if not dead and not restart:
        window.after(bg_speed * 2, animate_baseball, frame, x, y)


def check_touching_ground_or_ceiling():
    """Keeps the baseball within the 
    bounds of the window"""
    global paused
    top_y, bottom_y = canvas.bbox(baseball)[1], canvas.bbox(baseball)[3]
    if bottom_y >= bg_h + 9 or top_y <= -10:
        if (bottom_y >= bg_h + 9):
            move_object(baseball, 0, -50)
        else:
            move_object(baseball, 0, 50)
        game_over()


def overlapping():
    """Will check if the baseball is overlapping with either the top bat 
    or bottom bat, and will dynamically move the bat in response"""
    global strikes, balls, next_bat, dead, paused, restart
    if not dead and not restart:
        set_next_bat()
        a = canvas.bbox(baseball)
        b = canvas.bbox(up_bat_images[next_bat])
        c = canvas.bbox(down_bat_images[next_bat])

        if ((a[0] +
             5 < b[2] -
            11 and a[2] -
            5 > b[0] +
            20 and a[1] +
            5 < b[3] -
            11 and a[3] -
            5 > b[1] +
            5) or (a[0] +
           5 < c[2] -
            20 and a[2] -
            5 > c[0] +
            15 and a[1] +
            5 < c[3] -
            5 and a[3] -
            5 > c[1] +
                15)) and not immortality:
            strikes += 1
            next_bat += 1
            if strikes >= 3:
                game_over()
            set_ball_strike_images()
            if (a[0] + 5 < b[2] - 11 and a[2] - 5 > b[0] +
                    20 and a[1] + 5 < b[3] - 11 and a[3] - 5 > b[1] + 5):
                move_object(up_bat_images[next_bat - 1],
                            30 * bounce, -30 * bounce)
                move_object(baseball, -40 * bounce, 30 * bounce)
            if (a[0] + 5 < c[2] - 20 and a[2] - 5 > c[0] +
                    15 and a[1] + 5 < c[3] - 5 and a[3] - 5 > c[1] + 15):
                move_object(
                    down_bat_images[next_bat - 1], 30 * bounce, 30 * bounce)
                move_object(baseball, -10 * bounce, -30 * bounce)

        window.after(bg_speed, overlapping)


def move_object(item, x, y, repetitions=30):
    def moving(count):
        if count < repetitions:
            canvas.move(item, x, y)
            count += 1
            canvas.after(bg_speed, moving, count)
    moving(0)


# Placing and moving bats

def place_bats(offset=0):
    """Places bats onto the screen for the player to avoid."""
    global bat_images, up_bat_images, down_bat_images
    bat_images.append([])
    if crazy_mode:
        bat_images[-1].append(PhotoImage(file="backgrounds/up_bat_crazy.PNG"))
        bat_images[-1].append(PhotoImage(file="backgrounds/down_bat_crazy.PNG"))
    else:
        bat_images[-1].append(PhotoImage(file="backgrounds/up_bat.png"))
        bat_images[-1].append(PhotoImage(file="backgrounds/down_bat.png"))

    up_y = random.randint(0, 130)  # height of baseball sprite + 10 leeway
    up_bat_images.append(canvas.create_image(
        bg_w + offset, -up_y, anchor="n", image=bat_images[-1][1]))
    down_bat_images.append(canvas.create_image(
        bg_w + offset, -up_y + 200 + 100, anchor="n", image=bat_images[-1][0]))


def move_bats(up_bat_images, down_bat_images):
    """ move bats across the left of the screen, spawning new bats when existing bats move out of the window (and deleting such bats)"""
    global paused, next_bat
    if not paused and not dead:
        to_delete = []
        # Move all existing bats by a consistent amount
        for i in range(len(up_bat_images)):
            canvas.move(up_bat_images[i], -10, 0)
            canvas.move(down_bat_images[i], -10, 0)
            x1, y1, x2, y2 = canvas.bbox(up_bat_images[i])
            if x2 <= 0:
                to_delete.append(i)      # Delete out-of-window images
        for i in reversed(to_delete):  # Reverse to avoid index errors
            canvas.delete(up_bat_images[i])
            canvas.delete(down_bat_images[i])
            del up_bat_images[i]
            del down_bat_images[i]
            next_bat -= 1
            place_bats(bg_w / 3 * 2)  # place bats for every deleted bats
    if not dead and not restart:
        window.after(bg_speed, move_bats, up_bat_images, down_bat_images)


def set_next_bat():
    """ Will find the next closest bat the baseball will have to dodge"""
    global balls, score, next_bat
    x1, y1, x2, y2 = canvas.bbox(baseball)
    if x1 > canvas.bbox(up_bat_images[next_bat])[2]:
        balls += 1
        if balls >= 4:
            score += 1
            balls = 0
        next_bat += 1
        set_ball_strike_images()
        set_score_text()


def set_score_text():
    """Updates the score text every bg_speed ms"""
    score_label.config(text=f"{score}")


# Game over screen


def on_focus_in_game_over(event):
    """When clicked, delete enter name text to allow user to enter thier actual name"""
    try:
        if game_over_buttons[1].get() == "Enter Name":
            game_over_buttons[1].delete(0, END)
    except BaseException:
        pass


def on_focus_out_in_game_over(event):
    """When unclicked, delete text in the entry widget and put placeholder text- enter name"""
    try:
        if not game_over_buttons[1].get():
            game_over_buttons[1].insert(0, "Enter Name")
    except BaseException:
        pass


def game_over():
    """ Creates a game over menu """
    global dead, restart
    dead = True
    restart = True
    score_label.place_forget()
    game_over_buttons.append(
        canvas.create_rectangle(
            50,
            60,
            bg_w - 50,
            250,
            outline="black",
            fill="#470000",
            width=2))
    game_over_buttons.append(Entry(window, width=15))
    game_over_buttons[1].insert(0, "Enter Name")
    # if clicked entry, remove placeholder text
    game_over_buttons[1].bind("<FocusIn>", on_focus_in_game_over)
    # if not clicked entry, place placeholder text
    game_over_buttons[1].bind("<FocusOut>", on_focus_out_in_game_over)
    game_over_buttons[1].place(x=200, y=147)

    game_over_buttons.append(
        Button(
            window,
            text="Submit",
            command=lambda: leaderboard_save(
                game_over_buttons[1].get()),
            highlightbackground='red',
            font=(
                "Comic Sans MS",
                16),
            width=3,
            height=1))  # saves name to leaderboard when clicked
    game_over_buttons[2].place(x=370, y=145)
    game_over_buttons.append(
        canvas.create_oval(
            50,
            60,
            bg_w - 50,
            250,
            outline="black",
            fill="green",
            width=2))
    game_over_buttons.append(
        canvas.create_text(
            290, 100, text="GAME OVER", font=(
                "Comic Sans MS", 30)))
    game_over_buttons.append(
        canvas.create_text(
            290, 200, text=f"Score: {score}", font=(
                "Comic Sans MS", 20)))


def clear_game_over_screen():
    """Clears all elements from the game-over screen."""
    for item in game_over_buttons:
        if isinstance(item, int):  # (rectangle)
            canvas.delete(item)
        else:  # (Entry, Button)
            item.destroy()
    game_over_buttons.clear()


### Loading and saving the leaderbaord ##

def leaderboard_load():
    clear_home_buttons()
    with open("leaderboard.txt", "r") as file:
        data = [line.strip().split(',') for line in file.readlines()]
        top_three = sorted(data, key=lambda x: int(x[0]), reverse=True)
    leaderboard_buttons.append(
        canvas.create_text(
            295,
            150,
            fill="#470000",
            text=f"Score: {top_three[0][0]} | Name: {top_three[0][1]}",
            font=(
                "Comic Sans MS",
                15)))
    leaderboard_buttons.append(
        canvas.create_text(
            295,
            180,
            fill="#470000",
            text=f"Score: {top_three[1][0]} | Name: {top_three[1][1]}",
            font=(
                "Comic Sans MS",
                15)))
    leaderboard_buttons.append(
        canvas.create_text(
            295,
            210,
            fill="#470000",
            text=f"Score: {top_three[2][0]} | Name: {top_three[2][1]}",
            font=(
                "Comic Sans MS",
                15)))
    leaderboard_buttons.append(
        canvas.create_text(
            295,
            240,
            fill="#470000",
            text=f"Score: {top_three[3][0]} | Name: {top_three[3][1]}",
            font=(
                "Comic Sans MS",
                15)))
    leaderboard_buttons.append(
        canvas.create_text(
            295,
            270,
            fill="#470000",
            text=f"Score: {top_three[4][0]} | Name: {top_three[4][1]}",
            font=(
                "Comic Sans MS",
                15)))
    leaderboard_buttons.append(
        Button(
            window,
            text="Back",
            command=lambda: back(leaderboard_buttons),
            highlightbackground='green',
            font=(
                "Comic Sans MS",
                16)))
    leaderboard_buttons[-1].place(x=260, y=285)


def leaderboard_save(name):
    """Will save the player's name and score to a text file (leaderbaord.txt).
      WIll replace existing score if new score is > existing score"""
    already_on_leaderbaord = False
    with open("leaderboard.txt", "r") as file:
        # get leaderbaord text data in array form  [[score, name]]
        data = [line.strip().split(',') for line in file.readlines()]
    replacement_data = data

    for i, j in enumerate(data):
        if name == j[1]:   # if name found in leaderboard data ...
            already_on_leaderbaord = True
            if score > int(j[0]):   # uopdate if new score is > existing score
                replacement_data[i][0] = str(score)
            break

    # reqrite file with new data if existing score updated or name found,
    # otherwise just append data. Then return to the home screen
    if replacement_data != data or already_on_leaderbaord:
        with open("leaderboard.txt", "w") as file:
            file.write("\n".join([",".join(entry)
                       for entry in replacement_data]) + "\n")
        clear_game_over_screen()
        reset()
        home_menu()
    elif name != "Enter Name":
        with open("leaderboard.txt", "a") as file:
            file.write(str(score) + "," + name + '\n')
        clear_game_over_screen()
        reset()
        home_menu()


def save():
    """ Save the players current progress. Will write the positions of background images and bat positions, 
    numer of balls and strikes, as well as the score to a text file (to be loaded later)"""
    with open("saved_game.txt", "w") as file:
        file.write(str(bg_choice) + '\n')
        cordinate_format = "{},{}"
        for i in range(3):
            file.write(cordinate_format.format(str(canvas.coords(previous_img[i])[
                       0]), str(canvas.coords(previous_img[i])[1])) + '\n')
            file.write(cordinate_format.format(str(canvas.coords(current_img[i])[
                       0]), str(canvas.coords(current_img[i])[1])) + '\n')
            file.write(cordinate_format.format(str(canvas.coords(next_img[i])[
                       0]), str(canvas.coords(next_img[i])[1])) + '\n')
        for i in range(len(up_bat_images)):
            file.write(cordinate_format.format(str(canvas.coords(up_bat_images[i])[
                       0]), str(canvas.coords(up_bat_images[i])[1])) + '\n')
            file.write(cordinate_format.format(str(canvas.coords(down_bat_images[i])[
                       0]), str(canvas.coords(down_bat_images[i])[1])) + '\n')
        file.write(cordinate_format.format(
            str(canvas.coords(baseball)[0]), str(canvas.coords(baseball)[1])) + '\n')
        file.write(str(bg_speed) + '\n')
        file.write(str(time_start) + '\n')
        file.write(str(last_update) + '\n')
        file.write(str(balls) + '\n')
        file.write(str(strikes) + '\n')
        file.write(str(score) + '\n')


def load():
    """Recreates background and bat images placing them in the saved lcoations, 
    as well as retrieving score, balls and strikes"""
    global balls, strikes, score, bg_img, ball_image, loaded_bg_img, next_bat, bg_speed, time_start, last_update

    for widget in pause_widgets:  # clear pause menu
        try:
            widget.place_forget()
        except BaseException:
            canvas.delete(widget)

    # For recreating background image locations
    with open("saved_game.txt", "r") as file:
        bg_choice = int(file.readline())
        loaded_bg_img = PhotoImage(
            file=f"backgrounds/nature_{bg_choice}/1.png")
        bg_img = canvas.create_image(0, 0, anchor="nw", image=loaded_bg_img)

        for i in range(3):
            x1, y1 = file.readline().split(',')
            y1.replace('\n', '')
            x2, y2 = file.readline().split(',')
            y2.replace('\n', '')
            x3, y3 = file.readline().split(',')
            y3.replace('\n', '')

            images_list.append([])
            images_list[-1].append(PhotoImage(
                file=f"backgrounds/nature_{bg_choice}/{i+2}.png"))
            images_list[-1].append(PhotoImage(
                file=f"backgrounds/nature_{bg_choice}/{i+2}.png"))
            images_list[-1].append(PhotoImage(
                file=f"backgrounds/nature_{bg_choice}/{i+2}.png"))

            current_img[i] = canvas.create_image(
                x1, y1, anchor="nw", image=images_list[-1][0])
            previous_img[i] = canvas.create_image(
                x2, y2, anchor="nw", image=images_list[-1][1])
            next_img[i] = canvas.create_image(
                x3, y3, anchor="nw", image=images_list[-1][2])

        # For recreating bat image locations
        for i in range(5):
            x1, y1 = file.readline().split(',')
            y1.replace('\n', '')
            x2, y2 = file.readline().split(',')
            y2.replace('\n', '')
            bat_images.append([])
            bat_images[-1].append(PhotoImage(file="backgrounds/up_bat.png"))
            bat_images[-1].append(PhotoImage(file="backgrounds/down_bat.png"))
            up_bat_images.append(canvas.create_image(
                x1, y1, anchor="n", image=bat_images[-1][1]))
            down_bat_images.append(canvas.create_image(
                x2, y2, anchor="n", image=bat_images[-1][0]))

        # For recreating baseball image location
        x1, y1 = file.readline().split(',')
        y1.replace('\n', '')
        ball_image = canvas.create_image(
            x1, y1, anchor="nw", image=loaded_ball_image)
        # recretatng difficulty
        bg_speed = int(file.readline())
        time_start = float(file.readline())
        last_update = float(file.readline())
        # recreating score
        balls = int(file.readline())
        strikes = int(file.readline())
        score = int(file.readline())
        next_bat = 1

        load_gameplay(float(x1), float(y1))


def reset():
    """resets the state of the game for the user to start again"""
    global up_bat_images, down_bat_images, bat_images, next_bat, loaded_baseball_image, baseball, flap, paused, pause_label, pause_widgets, strikes, balls, score, strike_image, loaded_ball_image, ball_image, loaded_strike_image, dead, canvas, previous_img, current_img, next_img, loaded_bg_img, bg_choice, bg_img, images_list, bg_speed, home_screen, home_buttons, settings_buttons, game_over_buttons, window, restart, time_start, last_update, score_label
    # Making the follwoing variables global keeps them from being removed from
    # stack during garbage collection
    previous_img = [None, None, None]
    current_img = [None, None, None]
    next_img = [None, None, None]
    loaded_bg_img = None
    bg_img = None
    images_list = []
    up_bat_images = []
    down_bat_images = []
    bat_images = []
    next_bat = 0
    loaded_baseball_image = None
    baseball = None
    flap = False
    paused = False
    pause_label = Label(
        window,
        text="Paused",
        font=(
            "Comic Sans MS",
            30),
        bg="cyan",
        fg="white")
    pause_widgets = []
    strikes = 0
    balls = 0
    loaded_strike_image = PhotoImage(file="strike_labels/pixil-frame-0.png")
    loaded_ball_image = PhotoImage(file="ball_labels/pixil-frame-4.png")
    strike_image = None
    ball_image = None
    score = 0
    score_label = Label(
        window,
        text=f"{score}",
        font=(
            "Comic Sans MS",
            30),
        bg="cyan",
        fg="white")
    window.bind("<n>", pause_menu)
    window.bind("<b>", boss_key)
    window.bind("<space>", do_flap)
    home_screen = PhotoImage(file="backgrounds/home_screen.png")
    home_buttons = []
    settings_buttons = []
    game_over_buttons = []
    dead = False
    time_start = 0
    last_update = 0


def start_gameplay():
    """initiates the loops for checking overlaps, moving backgrounds and bats, when the user starts a new game """
    global bg_img, dead, restart, time_start, bg_speed
    dead = False
    restart = False  # return to 'alive' state
    score_label.place(rely=0.03, relx=0.5, anchor="n")
    time_start = time.time()
    if crazy_mode or slow:
        bg_speed = 40 * 3
    else:
        bg_speed = 40
    if crazy_mode:
        # use 'detroit' style for crazy mode, starting from frame 5
        animate_baseball(5, 50, bg_h / 3)
    else:
        animate_baseball(1, 50, bg_h / 3)

    create_moving_background()

    clear_home_buttons()

    for i in range(5):
        place_bats((bg_w / 3) * i)

    move_bats(up_bat_images, down_bat_images)
    overlapping()
    set_score_text()
    set_ball_strike_images()


def clear_home_buttons():
    """Removes the home buttons from the current screen"""
    for button in home_buttons:
        button.destroy()
    home_buttons.clear()


def load_gameplay(x, y):
    """initiates the loops for checking overlaps, moving backgrounds and bats, when the user loads  thier existing progress """
    global bg_img, dead, restart, bg_speed, previous_img, current_img, next_img
    # # Display the image in the window
    dead = False
    restart = False
    score_label.place(rely=0.03, relx=0.5, anchor="n")
    if crazy_mode:
        animate_baseball(5, x, y)
    else:
        animate_baseball(1, x, y)
    clear_home_buttons()
    move_bats(up_bat_images, down_bat_images)
    overlapping()
    set_score_text()
    set_ball_strike_images()
    move_bg([5, 10, 15], previous_img, current_img, next_img)


## Settings menu functions ##


def key_pressed_pause():
    """ Set up a temporary binding to capture the key """
    window.bind("<KeyPress>", capture_key_pause)


def capture_key_pause(event):
    """ Binds key to bpasue menu """
    messagebox.showinfo("Key Captured", f"Pause is now: {event.keysym}")
    window.bind(f"<{event.keysym}>", lambda e: pause_menu())
    # Unbind the temporary capture
    window.unbind("<KeyPress>")


def key_pressed_boss_key():
    """ Set up a temporary binding to capture the key """
    window.bind("<KeyPress>", capture_boss_key)


def capture_boss_key(event):
    """ Binds key to boss_key function """
    messagebox.showinfo("Key Captured", f"Boss key is now: {event.keysym}")
    window.bind(f"<{event.keysym}>", lambda e: boss_key(event=None))
    # Unbind the temporary capture
    window.unbind("<KeyPress>")


def key_pressed_flap():
    """ Set up a temporary binding to capture the key """
    window.bind("<KeyPress>", capture_flap)


def capture_flap(event):
    """ Binds key to flap """
    messagebox.showinfo("Key Captured", f"Flap is now: {event.keysym}")
    window.bind(f"<{event.keysym}>", lambda e: do_flap(event=None))
    # Unbind the temporary capture
    window.unbind("<KeyPress>")


def settings_menu():
    """Creates a settings menu with options to bind keys, change background, and enter cheatcodes"""
    def set_background(choice):
        """sets background choice to user's choice"""
        global bg_choice
        bg_choice = choice

    def cheat_codes(input):
        """Enables/disables 3 cheatcodes (immortality, slowness, and a crazy mode- 
        (detroit style pizza mode, very slow, and abnormal bouncing)"""
        global bg_speed, immortality, slow, crazy_mode, bounce
        if input == "pavlos":
            immortality = not immortality
            if immortality:
                messagebox.showinfo(
                    "CHEAT CODE ACTIVATED",
                    "CHEAT CODE ACTIVATED: pavlos gives immortatility (no strikes but dont fly too close to the sun...)")
            else:
                messagebox.showinfo(
                    "CHEAT CODE DEACTIVATED",
                    "CHEAT CODE DEACTIVATED: pavlos gives immortatility (no strikes but dont fly too close to the sun...)")
        if input == "slow":
            slow = not slow
            if slow:
                messagebox.showinfo(
                    "CHEAT CODE ACTIVATED",
                    "CHEAT CODE ACTIVATED: slow makes the game reeeeeaaaaaalllllly sloooooooowoooooooowwww")
                bg_speed *= 3
            else:
                messagebox.showinfo(
                    "CHEAT CODE DEACTIVATED",
                    "CHEAT CODE DEACTIVATED: slow makes the game reeeeeaaaaaalllllly sloooooooowoooooooowwww")
                bg_speed /= 3

        if input == "mcging":
            crazy_mode = not crazy_mode
            if crazy_mode:
                messagebox.showinfo(
                    "CHEAT CODE ACTIVATED",
                    "CHEAT CODE ACTIVATED: Crazy mode :)")
                bg_speed *= 3
                bounce *= 2
            else:
                messagebox.showinfo(
                    "CHEAT CODE DEACTIVATED",
                    "CHEAT CODE DEACTIVATED: Crazy mode :)")
                bg_speed /= 3
                bounce /= 2

    clear_home_buttons()
    settings_buttons.append(
        Button(
            window,
            text="BIND PAUSE MENU",
            command=key_pressed_pause,
            highlightbackground='red',
            font=(
                "Comic Sans MS",
                10),
            width=10,
            height=1))
    canvas.create_window(190, 130, anchor="nw", window=settings_buttons[0])
    settings_buttons.append(
        Button(
            window,
            text="BIND BOSS KEY",
            command=key_pressed_boss_key,
            highlightbackground='red',
            font=(
                "Comic Sans MS",
                10),
            width=10,
            height=1))
    canvas.create_window(300, 130, anchor="nw", window=settings_buttons[1])
    settings_buttons.append(
        Button(
            window,
            text="BIND FLAP",
            command=key_pressed_flap,
            highlightbackground='red',
            font=(
                "Comic Sans MS",
                10),
            width=6,
            height=1))
    canvas.create_window(255, 160, anchor="nw", window=settings_buttons[2])

    settings_buttons.append(Entry(window, width=15, bg="black"))
    settings_buttons[3].insert(0, "Enter Cheatcode")
    settings_buttons[3].focus_set()
    settings_buttons[3].place(x=180, y=190)

    settings_buttons.append(
        Button(
            window,
            text="Submit",
            command=lambda: cheat_codes(
                settings_buttons[3].get()),
            highlightbackground='red',
            font=(
                "Comic Sans MS",
                10),
            width=3,
            height=1))
    canvas.create_window(330, 190, anchor="nw", window=settings_buttons[4])

    settings_buttons.append(
        Button(
            window,
            text="DISABLE CHEATS",
            command=disable_cheats,
            highlightbackground='red',
            font=(
                "Comic Sans MS",
                10),
            width=10,
            height=1))
    canvas.create_window(240, 220, anchor="nw", window=settings_buttons[5])

    settings_buttons.append(Spinbox(window, from_=1, to=6, width=5))
    canvas.create_window(190, 250, anchor="nw", window=settings_buttons[6])

    settings_buttons.append(
        Button(
            window,
            text="Background Choice",
            command=lambda: set_background(
                int(
                    settings_buttons[6].get())),
            highlightbackground='red',
            font=(
                "Comic Sans MS",
                10),
            width=10,
            height=1))  # Adjust 'from_' and 'to' as needed
    canvas.create_window(270, 250, anchor="nw", window=settings_buttons[7])

    settings_buttons.append(
        Button(
            window,
            text="Back",
            command=lambda: back(settings_buttons),
            highlightbackground='red',
            font=(
                "Comic Sans MS",
                10),
            width=6,
            height=1))
    canvas.create_window(255, 280, anchor="nw", window=settings_buttons[8])


def disable_cheats():
    """disables immortaality cheat, slow cheat and crazy mode cheat"""
    global bg_speed, immortality, slow, crazy_mode, bounce
    if immortality:
        immortality = False
    if slow:
        slow = False
        bg_speed /= 3
    if crazy_mode:
        crazy_mode = False
        bg_speed /= 3
        bounce /= 2


def home_menu():
    """ loads the home menu background, alongside all the home menu option (play, load, leaderboard, settings)"""
    canvas.create_image(0, 0, anchor='nw', image=home_screen)
    home_buttons.append(
        Button(
            window,
            text="Play",
            command=start_gameplay,
            highlightbackground='green',
            font=(
                "Comic Sans MS",
                16),
            width=10,
            height=1))
    canvas.create_window(
        10 + bg_w / 2,
        150,
        anchor="center",
        window=home_buttons[0])
    home_buttons.append(
        Button(
            window,
            text="Load",
            command=load,
            highlightbackground='green',
            font=(
                "Comic Sans MS",
                16),
            width=10,
            height=1))
    canvas.create_window(
        10 + bg_w / 2,
        200,
        anchor="center",
        window=home_buttons[1])
    home_buttons.append(
        Button(
            window,
            text="Leaderboard",
            command=leaderboard_load,
            highlightbackground='green',
            font=(
                "Comic Sans MS",
                16),
            width=10,
            height=1))
    canvas.create_window(
        10 + bg_w / 2,
        250,
        anchor="center",
        window=home_buttons[2])
    home_buttons.append(
        Button(
            window,
            text="Settings",
            command=settings_menu,
            highlightbackground='green',
            font=(
                "Comic Sans MS",
                16),
            width=10,
            height=1))
    canvas.create_window(
        10 + bg_w / 2,
        300,
        anchor="center",
        window=home_buttons[3])
    home_buttons.append(
        Button(
            window,
            text="X",
            command=quit,
            highlightbackground='red',
            font=(
                "Comic Sans MS",
                10),
            width=1,
            height=1))
    canvas.create_window(bg_w, 0, anchor="ne", window=home_buttons[4])


### pause menu functions  ###


def toggle_pause(event):
    """Toggle the paused state on key press and display a pause menu"""
    global paused, dead, boss_key_pressed, restart
    if not dead and not boss_key_pressed and not restart:
        paused = not paused


def pause_menu(event=None):
    """Displays a home menu with the options to save current progress, return home or quit the game"""
    toggle_pause(event=None)
    if paused and not dead and not restart:
        pause_widgets.append(
            canvas.create_rectangle(
                50,
                60,
                bg_w - 50,
                250,
                outline="black",
                fill="blue",
                width=2))
        pause_widgets.append(pause_label)
        pause_widgets[1].place(x=240, y=70)
        pause_widgets.append(
            Button(
                window,
                text="Save",
                command=save,
                highlightbackground='green',
                font=(
                    "Comic Sans MS",
                    16),
                width=10,
                height=1))
        pause_widgets[2].place(x=225, y=120)
        pause_widgets.append(
            Button(
                window,
                text="Home",
                command=lambda: back(pause_widgets),
                highlightbackground='green',
                font=(
                    "Comic Sans MS",
                    16),
                width=10,
                height=1))
        pause_widgets[3].place(x=225, y=160)
        pause_widgets.append(
            Button(
                window,
                text="Quit",
                command=quit,
                highlightbackground='green',
                font=(
                    "Comic Sans MS",
                    16),
                width=10,
                height=1))
        pause_widgets[4].place(x=225, y=200)
    else:
        for widget in pause_widgets:  # remove pause menu on second click
            try:
                widget.place_forget()
            except BaseException:
                canvas.delete(widget)


## General widget clearing functions ###

def back(widgets_type):
    """ Defines a go back to home menu while the player is playing."""
    global restart
    restart = True  # setting dead to true allows us to signal to 'stop' all after loops
    score_label.place_forget()
    widget_clear(widgets_type)
    # Clear the list
    widgets_type.clear()
    reset()
    home_menu()


def widget_clear(widgets_type):
    """Removes all existing canvas widets of a certain menu from a screen"""
    score_label.place_forget()
    for widget in widgets_type:
        try:
            # For Button widgets, use place_forget
            widget.destroy()
        except BaseException:
            # For canvas items, use canvas.delete
            canvas.delete(widget)


def DifficultyIncrease():
    """Increases difficulty dynamically the further ther user progresses into the game"""
    global time_start, last_update, bg_speed, crazy_mode, slow
    time_elapsed = time.time() - time_start
    if (time_elapsed > last_update + 20 and not crazy_mode and not slow):
        last_update = time_elapsed
        bg_speed *= 0.90
        bg_speed = int(bg_speed)


window = Tk()
ws = window.winfo_screenwidth()
hs = window.winfo_screenheight()
bg_w = 576
bg_h = 324


# tkinter variable for .wait_variable()
window.geometry(f'%dx%d+%d+%d' %
                (bg_w, bg_h, (ws / 2) - (bg_w / 2), (hs / 2) - (bg_h / 2)))
canvas = Canvas(window, bg="black", width=bg_w, height=bg_h)
canvas.pack()
elements = 3
# Making the following variables global keeps them from being removed from
# stack during garbage collection

# background
previous_img = [None, None, None]
current_img = [None, None, None]
next_img = [None, None, None]
loaded_bg_img = None
bg_img = None
bg_choice = random.randrange(1, 7)
images_list = []

# Spped of moving background (aka difficulty)
bg_speed = 40

# stores the bats
up_bat_images = [] 
down_bat_images = []
bat_images = []
# pointer to the above lists
next_bat = 0


# stores the baseball
loaded_baseball_image = None
baseball = None
flap = False

# Baseball image
boss_key_image = None
loaded_boss_key_image = PhotoImage(file="backgrounds/maths.png")
boss_key_pressed = False

# pause menu icons
paused = False
pause_label = Label(
    window,
    text="Paused",
    font=(
        "Comic Sans MS",
        30),
    bg="cyan",
    fg="white")
pause_widgets = []


# score
strikes = 0
balls = 0
loaded_strike_image = PhotoImage(file="strike_labels/pixil-frame-0.png")
loaded_ball_image = PhotoImage(file="ball_labels/pixil-frame-4.png")
strike_image = None
ball_image = None
score = 0
score_label = Label(
    window,
    text=f"{score}",
    font=(
        "Comic Sans MS",
        30),
    bg="cyan",
    fg="white")


home_screen = PhotoImage(file="backgrounds/home_screen.png")
home_buttons = []


settings_buttons = []


game_over_buttons = []
dead = False     # when the players hits the ceiling, the floor or  3 bats, this flag will be true, and is used by the after loops to stop them
restart = True  # restart is distinguished from dead, in that we would still need to use the boss key when dead and when we restart the game


leaderboard_buttons = []


# cheat_codes
immortality = False  # prevents player from getting strikes
slow = False  # will sacle how much the objects bounce after collsiion from default values of dynamic movement
# will sacle how much the objects bounce after collsiion from default
# values of dynamic movement
crazy_mode = False
bounce = 1  # will sacle how much the objects bounce after collsiion from default values of dynamic movement


# measuring time for dynamic difficulty
time_start = 0
last_update = 0


home_menu()


window.mainloop()
