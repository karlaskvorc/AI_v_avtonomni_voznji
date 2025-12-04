import airsim
import time
import numpy
from tkinter import messagebox
from tkinter import *
from PIL import ImageTk,Image
import io
import socket
import random
import cv2 as cv2
import threading


tece = False
slika = None

klient = None
kontrole = None

zaviram = False

zelena = "#3d9800"
rdeca = "#ba0008"

TCP_IP = '127.0.0.1'
TCP_PORT = 1234

global_client = None

global_piksli = 0

def Levo(client, car_controls):
    car_controls.throttle = 0.5
    car_controls.steering = -1
    client.setCarControls(car_controls)

def Desno(client, car_controls):
    car_controls.throttle = 0.5
    car_controls.steering = 1
    client.setCarControls(car_controls)

def Naravnost(client, car_controls):
    car_controls.throttle = 0.5
    car_controls.steering = 0
    car_controls.brake = 0
    client.setCarControls(car_controls)


def Poslji(msg):
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.connect((TCP_IP, TCP_PORT))
    s.send(msg)
    s.close()


def Vizualizacija(client, car_controls):
    Poslji(b'racunalnik naravnost')
    levo = True
    
    if levo == True:
        Poslji(b'levo racunalnik')
        time.sleep(0.1)
        Levo(client, car_controls)
        levo = False
    else:
        Poslji(b'desno racunalnik')
        time.sleep(0.1)
        Desno(client, car_controls)
        levo = True

    time.sleep(2)

def AnalizaTarce(image, text_log):
    avg_r = 107
    avg_g = 81
    avg_b = 75

    avg_r_2 = 91
    avg_g_2 = 102
    avg_b_2 = 116


    Napaka = 30

    tarca_ravno = False
    tarca_na_vidiku = False
    tarca_levo = True


    blue_channel, green_channel, red_channel = numpy.transpose(numpy.reshape(image, (-1, 3)))

    rdeca_indeksi = numpy.where(abs(red_channel - avg_r) < Napaka, 1, 0)
    zelena_indeksi = numpy.where(abs(green_channel - avg_g) < Napaka, 1, 0)
    modra_indeksi = numpy.where(abs(blue_channel - avg_b) < Napaka, 1, 0)

    HEIGTH = 600
    WIDTH = 800
    f = WIDTH / 2

    #matrika = np.reshape(rdeca_indeksi, (HEIGHT, WIDTH))

    tmp_piksli = 0

    zgoraj = False

    tarca_vidna = False

    stej = 0
    for i in range(0, rdeca_indeksi.size):
        if rdeca_indeksi[i] == 1 and zelena_indeksi[i] == 1 and modra_indeksi[i] == 1:
            tmp_piksli += 1
            
            if zgoraj == False and i < (HEIGTH * WIDTH):
                zgoraj = True


               
            if tarca_vidna == False:
                if stej < f - 100: #  levo
                        text_log.insert(END, "Tarca na vidiku levo. ")
                elif stej > (f + 100):
                    text_log.insert(END, "Tarca na vidiku desno. ")
                else:
                    text_log.insert(END, "Tarca na vidiku priblizno naravnost. ")

            tarca_vidna = True

            text_log.see(END)
            #break
        if tarca_vidna == False:
            stej += 1

        if stej == WIDTH:
            stej = 0


    global global_piksli

    if tarca_vidna == False:
        text_log.insert(END, "Ne najdem tarce\n")
        text_log.see(END)
    else:
        if zgoraj and (tmp_piksli < (global_piksli)):
            text_log.insert(END, "Razdalja do tarče se veča\n")
            text_log.see(END)
        else:
            text_log.insert(END, "\n")
            text_log.see(END)

    text_log.insert(END, "\n")
    text_log.see(END)

    time.sleep(0.5)
    
    #if tmp_piksli < (global_piksli):
    #    print("premaknila se tarca")
    #else:
    #    print("ni premika ", tmp_piksli, " ",  global_piksli)
    
    global_piksli = tmp_piksli

    #time.sleep(0.25)

def Ploscica(acc, text_log, rb_opcija):
    if rb_opcija.get() != 2:
        #print("ni 3 ampak ", rb_opcija)
        return
        pass

    min_levo = -0.900
    max_levo = -0.400
    
    min_desno = 0.400
    max_desno = 0.900


    min_gas = 0.400
    max_gas = 0.900

    min_zavora = -0.900
    max_zavora = -0.400

    global zaviram

    try:
        if acc["Y"] > min_levo and acc["Y"] < max_levo:
            #print("zavijam levo")
            text_log.insert(END, "Zavijam levo\n")
            text_log.see(END)
            Levo(klient, kontrole)
        elif acc["Y"] > min_desno and acc["Y"] < max_desno:
            #print("zavijam desno")
            text_log.insert(END, "Zavijam desno\n")
            text_log.see(END)
            Desno(klient, kontrole)
        else:
             kontrole.steering = 0
             klient.setCarControls(kontrole)

            #NaravnosT(klient, kontrole)
            #if zaviram == False:
            #    klient.throttle = 0.5
            #    klient.brake = 0
            #    klient.steering = 0
            #    klient.setCarControls(kontrole)
            #if zaviram == False:
            #    klient.steer = 0
            #    
            #    klient.setCarControls(kontrole)
            #    #Naravnost(klient, kontrole)
            #    #print("ni za v levo in niti za v desno")
             pass # ravno
        
        if acc["X"] > min_gas and acc["X"] < max_gas:
            #print("gas")
            text_log.insert(END, "Pospesujem\n")
            text_log.see(END)

            kontrole.throttle = 0.5
            kontrole.brake = 0  # da ne zavira več
            klient.setCarControls(kontrole)
            zaviram = False
        elif acc["X"] > min_zavora and acc["X"] < max_zavora:
            #print("zaviram")
            text_log.insert(END, "Zaviram\n")
            text_log.see(END)
            kontrole.brake = 1  # da zavira
            kontrole.steer = 0
            kontrole.throttle = 0.0

            #kontrole.is_manual_gear = True; # change back gear to auto
            #kontrole.manual_gear = 1  

            klient.setCarControls(kontrole)
            zaviram = True
            #car_controls.throttle = -1
            #
            #car_controls.is_manual_gear = True; # change back gear to auto
            #car_controls.manual_gear = 1  
            #
            #client.setCarControls(car_controls)

            #car_controls.throttle=0.5
            #car_controls.brake=0
            #car_controls.steering=0
            #client.setCarControls(car_controls)
        else:
            #car_controls.throttle = 0.5
            #client.setCarControls(car_controls)
            #Naravnost(klient, kontrole)
            #print("ni za v levo in niti za v desno")
            pass # ravno


    except Exception as napaka:
       #print("Napaka ploscica " + str(napaka))
       pass

    pass

def Kamera(image, lbl_image):
    pass



def poveziAirSim(btn_airsim_conn, lbl_image, text_log, lbl_curr_driver, rb_opcija, rb_1, rb_2):
    lbl_curr_driver.configure(text="ROČNO UPRAVLJANJE", bg=zelena)
    btn_airsim_conn.configure(text="STARTAJ SIMULACIJO  V UNITY-U. NA VOLJO IMAŠ PAR SEKUND ...", bg="#E1AB24")
    try:
        client = airsim.CarClient()
        client.confirmConnection()
    except:
        btn_airsim_conn.configure(text="VZPOSTAVI POVEZAVO Z AIRSIM SIMULATORJEM", bg=zelena)
        messagebox.showinfo("Opozorilo", "Povezava ni mogoča, Je AirSim v Unity-u pripravljen?")
        return
    
    btn_airsim_conn.configure(text="PREKINI POVEZAVO Z AIRSIM SIMULATORJEM", bg=rdeca)

    levo = True

    #print(POSPESKOMETER)

    global tece
    tece = True
    while tece == True:
        try: # komunikacija z simulatorjem
            if lbl_curr_driver["text"] == "ROČNO UPRAVLJANJE":
                client.enableApiControl(False)
                car_controls = airsim.CarControls()
                Poslji(b'mozgani')

            else:
                client.enableApiControl(True)
                car_controls = airsim.CarControls()

                Poslji(b'racunalnik')


                #Poslji(b'racunalnik naravnost')
                #
                #time.sleep(2)
                #
                #if levo == True:
                #    Poslji(b'levo racunalnik')
                #    time.sleep(0.1)
                #    Levo(client, car_controls)
                #    levo = False
                #else:
                #    Poslji(b'desno racunalnik')
                #    time.sleep(0.1)
                #    Desno(client, car_controls)
                #    levo = True
                


                #car_controls.throttle = 0.5
                #car_controls.steering = 0
                #client.setCarControls(car_controls)
                #print("Go Forward")
                #time.sleep(3)   # let car drive a bit
            
            global klient
            klient = client

            global kontrole
            kontrole = car_controls

            
          
            # pridobivanje podatkov iz AIRSIMA in izvajanje algoritmov nad temi podatki TODO
            car_state = client.getCarState()
            #text_log.insert(END, "Hitrost: " + str(car_state.speed) + "\n")
            #text_log.see(END)

            png_image = client.simGetImage("0", airsim.ImageType.Scene)
            #png_image = client.simGetImage("0", airsim.ImageType.Segmentation)
            f = open('image' + '.png', 'w+b')
            f.write(bytearray(png_image))
            image = cv2.imread('image.png')

            opcija = rb_opcija.get()

            if opcija == 1: #tarca
                AnalizaTarce(image, text_log)
            elif opcija == 2:
                pass
            elif opcija == 3:
                if lbl_curr_driver["text"] == "ROČNO UPRAVLJANJE":
                    #Ploscica()
                    pass
            elif opcija == 4:
                Vizualizacija(client, car_controls)

                  
            #try:
            #    for i in range (0, image.shape[0]):
            #        for j in range(0, image.shape[1]):
            #            b = image[i][j][0]
            #            g = image[i][j][1]
            #            r = image[i][j][2]
            #    
            #            if abs(avg_r - r) < Napaka and abs(avg_g - g) < Napaka and abs(avg_b - b) < Napaka:
            #                tarca_na_vidiku = True
            #    
            #                if j < ((image.shape[1]/2) - 100):
            #                    tarca_levo = True
            #                elif j > ((image.shape[1]/2) + 100):
            #                     tarca_levo = False
            #                else:
            #                    tarca_ravno = True
            #    
            #                break
            #    
            #        if tarca_na_vidiku == True:
            #            if tarca_ravno == False:
            #                if tarca_levo == True:
            #                    text_log.insert(END, "Tarca na vidiku levo\n")
            #    
            #                else:
            #                    text_log.insert(END, "Tarca na vidiku desno\n")
            #            else:
            #                 text_log.insert(END, "Tarca na vidiku približno naravnost\n")
            #    
            #            text_log.see(END)
            #            break
            #
            #    if tarca_na_vidiku == False:
            #        text_log.insert(END, "ne vidim tarče :(\n")
            #        text_log.see(END)
            #except:
            #    continue

            #time.sleep(1)


            global slika
            
            slikica = Image.open(io.BytesIO(bytearray(png_image)))
            #slikica = slikica.resize((500,400))
            
            
            slika = ImageTk.PhotoImage(slikica)
            
            
            lbl_image.config(image=slika)
            lbl_image.image = slika # garbage collector :)
            time.sleep(0.035) 
        except Exception as napaka:
            if "IO" in str(napaka) or "resized" in str(napaka) or "re-sized" in str(napaka):
                pass
            else:
                btn_airsim_conn.configure(text="VZPOSTAVI POVEZAVO Z AIRSIM SIMULATORJEM", bg=zelena)
                messagebox.showinfo("Opozorilo", "Povezava z AIRSIM simulatorjem je bila prekinjena oz. prišlo je do napake." + " " + str(napaka))
                tece = False



def prekiniAirSim(btn_air_sim_conn):
    global tece
    tece = False
    btn_air_sim_conn.configure(text="VZPOSTAVI POVEZAVO Z AIRSIM SIMULATORJEM", bg=zelena)



