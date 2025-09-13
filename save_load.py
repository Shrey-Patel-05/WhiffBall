from tkinter import Tk, PhotoImage, Label, IntVar,Radiobutton, Button, Canvas, messagebox, Entry, END, Frame, Spinbox
from PIL import Image, ImageTk
from leaderboard import leaderboard_save
from game_solution import load_gameplay
from globals import up_bat_images, down_bat_images, bat_images, next_bat, loaded_baseball_image, baseball, flap, paused, pause_label, pause_widgets, strikes, balls, score, strike_image, loaded_ball_image, ball_image, loaded_strike_image, dead, canvas, previous_img, current_img, next_img,loaded_bg_img, bg_choice, bg_img, images_list, bg_speed, home_screen, home_buttons, settings_buttons, game_over_buttons, window, restart, time_start, last_update, score_label, bg_w, bg_h

import random
import time

def load():
    """Recreates background and bat images placing them in the saved lcoations, as well as retrieving score, balls and strikes"""
    global balls, strikes, score,bg_img,ball_image, loaded_bg_img, next_bat, bg_speed, time_start, last_update
    
    for widget in pause_widgets:  # clear pause menu
        try:
            widget.place_forget()
        except:
            canvas.delete(widget)
            

    # For recreating background image locations
    with open("saved_game.txt","r") as file:
        bg_choice= int(file.readline())
        loaded_bg_img = PhotoImage(file= f"backgrounds/nature_{bg_choice}/1.png")
        bg_img =  canvas.create_image(0, 0, anchor="nw", image=loaded_bg_img)

        for i in range(3):
            x1, y1 = file.readline().split(',')
            y1.replace('\n', '')
            x2, y2 = file.readline().split(',')
            y2.replace('\n', '')
            x3, y3 = file.readline().split(',')
            y3.replace('\n', '')

            images_list.append([])
            images_list[-1].append( PhotoImage(file=f"backgrounds/nature_{bg_choice}/{i+2}.png"))
            images_list[-1].append( PhotoImage(file=f"backgrounds/nature_{bg_choice}/{i+2}.png"))
            images_list[-1].append( PhotoImage(file=f"backgrounds/nature_{bg_choice}/{i+2}.png"))

            current_img[i] = canvas.create_image(x1, y1, anchor="nw", image=images_list[-1][0])
            previous_img[i] = canvas.create_image(x2, y2, anchor="nw", image=images_list[-1][1])
            next_img[i] = canvas.create_image(x3, y3, anchor="nw", image=images_list[-1][2])

        # For recreating bat image locations
        for i in range(5):
            x1, y1 = file.readline().split(',')
            y1.replace('\n', '')
            x2, y2 = file.readline().split(',')
            y2.replace('\n', '')
            bat_images.append([])
            bat_images[-1].append(PhotoImage(file = "backgrounds/up_bat.png"))
            bat_images[-1].append(PhotoImage(file ="backgrounds/down_bat.png"))
            up_bat_images.append(canvas.create_image(x1,y1, anchor="n", image=bat_images[-1][1]))
            down_bat_images.append(canvas.create_image(x2,y2, anchor="n", image=bat_images[-1][0]))

        # For recreating baseball image location
        x1, y1 = file.readline().split(',')
        y1.replace('\n', '')
        ball_image = canvas.create_image(x1, y1, anchor="nw",image=loaded_ball_image)
        bg_speed=int(file.readline())
        time_start= float(file.readline())
        last_update= float(file.readline())
        balls= int(file.readline())
        strikes= int(file.readline())
        score= int(file.readline())
        next_bat = 1

        load_gameplay(float(x1), float(y1))


def save():
    """ Save the players current progress. Will write the positions of background images and bat positions, numer of balls and strikes, as well as the score to a text file (to be loaded later)"""
    with open("saved_game.txt","w") as file:
        file.write(str(bg_choice)+ '\n')
        cordinate_format= "{},{}"
        for i in range(3):
            file.write(cordinate_format.format(str(canvas.coords(previous_img[i])[0]),str(canvas.coords(previous_img[i])[1]))+ '\n')
            file.write(cordinate_format.format(str(canvas.coords(current_img[i])[0]),str(canvas.coords(current_img[i])[1]))+ '\n')
            file.write(cordinate_format.format(str(canvas.coords(next_img[i])[0]),str(canvas.coords(next_img[i])[1]))+ '\n')
        for i in range(len(up_bat_images)):
            file.write(cordinate_format.format(str(canvas.coords(up_bat_images[i])[0]),str(canvas.coords(up_bat_images[i])[1]))+ '\n')
            file.write(cordinate_format.format(str(canvas.coords(down_bat_images[i])[0]),str(canvas.coords(down_bat_images[i])[1]))+ '\n')
        file.write(cordinate_format.format(str(canvas.coords(baseball)[0]),str(canvas.coords(baseball)[1]))+ '\n')
        file.write(str(bg_speed)+ '\n')
        file.write(str(time_start)+ '\n')
        file.write(str(last_update)+ '\n')
        file.write(str(balls)+ '\n')
        file.write(str(strikes)+ '\n')
        file.write(str(score)+ '\n')


def on_focus_in_game_over(event):
    try:
        if game_over_buttons[1].get() == "Enter Name":
            game_over_buttons[1].delete(0, END)
    except:
        pass

def on_focus_out_in_game_over(event):
    try:
        if not game_over_buttons[1].get():
            game_over_buttons[1].insert(0, "Enter Name")
    except:
        pass




def game_over():
    """ Creates a game over menu """
    global dead, restart
    dead= True
    restart= True
    score_label.place_forget()
    game_over_buttons.append(canvas.create_rectangle(50, 60, bg_w- 50, 250, outline="black", fill="#470000", width=2))
    # entry text for leaderboard
    game_over_buttons.append(Entry(window, width=15))
    game_over_buttons[1].insert(0, "Enter Name")
    game_over_buttons[1].bind("<FocusIn>", on_focus_in_game_over)    # if clicked entry, remove placeholder text 
    game_over_buttons[1].bind("<FocusOut>", on_focus_out_in_game_over)   # if not clicked entry, place placeholder text 
    game_over_buttons[1].place(x=200, y=147)

    game_over_buttons.append(Button(window, text="Submit", command=lambda: leaderboard_save(game_over_buttons[1].get()), highlightbackground='red', font=("Comic Sans MS", 16), width=3, height=1 ))  # saves name to leaderboard when clicked
    game_over_buttons[2].place(x=370, y=145)
    game_over_buttons.append(canvas.create_oval(50, 60, bg_w- 50, 250, outline="black", fill="green", width=2))
    # game_over_buttons[3].place(x=370, y=20)
    game_over_buttons.append(canvas.create_text(290,100, text="GAME OVER", font=("Comic Sans MS", 30)))
    game_over_buttons.append(canvas.create_text(290,200, text=f"Score: {score}", font=("Comic Sans MS", 20)))

