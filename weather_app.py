import customtkinter
import requests
from config import API_KEY
from io import BytesIO
from PIL import Image
from datetime import datetime


def show_main():
    cover_frame.pack_forget()
    main_frame.pack(fill = "both",expand = True)
def deg_to_compass(deg):
    directions = ["North", "Northeast", "East", "Southeast", "South", "Southwest", "West", "Northwest"]
    index = round(deg/45) % 8
    return directions[index]
def define_aqi(aqi):
    labels = {1:"Good",2:"Fair",3:"Moderate",4:"Poor",5:"Very Poor"}
    return labels[aqi]
weather_colors = {
    "Clear":        "#f6c453",   
    "Clouds":       "#8a9bae",   
    "Rain":         "#4a6fa5",   
    "Drizzle":      "#6b8cae",   
    "Thunderstorm": "#3a3a5c",   
    "Snow":         "#dbe9f4",   
    "Mist":         "#9aa5b1",   
    "Fog":          "#9aa5b1",
    "Haze":         "#c9b78a",   
}
def get_weather():
    city = city_enter.get()
    api_key = API_KEY
    url = f"https://api.openweathermap.org/data/2.5/weather?q={city}&appid={api_key}"
    get_data = requests.get(url,timeout=5)
    if get_data.status_code == 200:
        
        data = get_data.json()
        temp_celsius = data["main"]["temp"] - 273.15
        temp_max_celsius = data["main"]["temp_max"] - 273.15
        temp_min_celsius = data["main"]["temp_min"] - 273.15
        humidity = data["main"]["humidity"]
        description = data["weather"][0]["description"]
        conditions = data["weather"][0]["main"]
        Location = f"{data["name"]},{data["sys"]["country"]}"
        wind_speed = data["wind"]["speed"] * 3.6
        wind_deg = data["wind"]["deg"]
        icon_code = data["weather"][0]["icon"]
        direction = deg_to_compass(wind_deg)
        lat = data["coord"]["lat"]
        lon = data["coord"]["lon"]
        aqi_url = f"http://api.openweathermap.org/data/2.5/air_pollution?lat={lat}&lon={lon}&appid={api_key}"
        get_aqi = requests.get(aqi_url)
        if get_aqi.status_code == 200:
            data_aqi = get_aqi.json()
            aqi = data_aqi["list"][0]["main"]["aqi"]
            aqi_in_words = define_aqi(aqi)
            aqi_value.configure(text = f"{aqi_in_words}")
            icon_url = f"https://openweathermap.org/img/wn/{icon_code}@2x.png"
        icon_response = requests.get(icon_url)
        icon_image = Image.open(BytesIO(icon_response.content))
        weather_icon = customtkinter.CTkImage(
            light_image=icon_image, dark_image=icon_image, size=(90, 90)
        )
        location_label.configure(text = Location,image = weather_icon)
        temp_label.configure(text = f"{round(temp_celsius)}°C")
        humidity_value.configure(text = f"{humidity}%")
        description_value.configure(text = f"{description}")
        wind_value.configure(text = f" {round(wind_speed,1)}km/h")
        direction_value.configure(text =f"{direction}" )
        error_label.configure(text="")
        colors = weather_colors.get(conditions,"#1EB1C2")
        temp_label.configure(text_color = colors)
        conditions_value.configure(text = conditions,text_color = colors)
        try:
            forecast_url = f"https://api.openweathermap.org/data/2.5/forecast?q={city}&appid={api_key}"
            forecast = requests.get(forecast_url).json()
            today = datetime.now().strftime("%Y-%m-%d")
            temps_today = [entry["main"]["temp"] for entry in forecast["list"]
                           if entry["dt_txt"].startswith(today)]
            if temps_today:
                temp_max_value.configure(text=f"{round(temp_max_celsius)}°C")
                temp_min_value.configure(text=f"{round(temp_min_celsius)}°C")
        except Exception as e:
            print("Forecast failed:", e)

        card.grid()
    else:
        card.grid_remove()
        error_label.configure(text="City not found. Try again.")
search_after_id = None

def update_suggestions(event):
    global search_after_id
    if search_after_id:
        app.after_cancel(search_after_id)   
    search_after_id = app.after(300, fetch_suggestions)  

def fetch_suggestions():
    text = city_enter.get()
    if len(text) < 3: 
        suggestion_frame.place_forget()
        return
    try:
        url = f"http://api.openweathermap.org/geo/1.0/direct?q={text}&limit=5&appid={API_KEY}"
        results = requests.get(url).json()
    except Exception:
        return

    for w in suggestion_frame.winfo_children():
        w.destroy()

    if not results:
        suggestion_frame.place_forget()
        return

    for place in results:
        label = f"{place['name']}, {place.get('state','')} {place['country']}"
        btn = customtkinter.CTkButton(
            suggestion_frame, text=label, anchor="w",
            fg_color="transparent", hover_color="#2a3b4d",
            command=lambda p=place: choose(p)        
        )
        btn.pack(fill="x", padx=2, pady=1)

    suggestion_frame.place(relx=0.05, rely=0.09, relwidth=0.6) 
    suggestion_frame.lift()

def choose(place):
    city_enter.delete(0, "end")
    city_enter.insert(0, place["name"])
    suggestion_frame.place_forget()                 
    get_weather()
    parts = [place["name"], place.get("state", ""), place["country"]]   # ← ADD
    full = ", ".join(p for p in parts if p)
    location_label.configure(text=full)                                  
app = customtkinter.CTk()
app.title("Weather Checker")
app.geometry("390x833")
customtkinter.set_appearance_mode("dark")
cover_frame = customtkinter.CTkFrame(app,fg_color="#2a3b4d")
main_frame = customtkinter.CTkFrame(app)
main_frame.grid_rowconfigure(2, weight=1)
# cover pages
bg = customtkinter.CTkImage(light_image=Image.open("cover_frame.png"),dark_image=Image.open("cover_frame.png"),size=(390,833))
bg_label = customtkinter.CTkLabel(cover_frame,image=bg,text="")
bg_label.place(relx = 0,rely = 0,relwidth =1,relheight = 1)
explore_button = customtkinter.CTkButton(cover_frame,text="Explore",width = 200,height = 50,corner_radius=25,bg_color="transparent",fg_color="#2a3b4d",font=customtkinter.CTkFont(size=20,weight="bold"),command=show_main,hover_color="#3a4d63")
explore_button.place(relx = 0.5,rely = 0.65, anchor = "center")
pulse_w = 200
growing = True
def pulse():
    global pulse_w,growing
    if growing:
        pulse_w += 1
        if pulse_w >= 215:
            growing = False
    else:
        pulse_w -= 1
        if pulse_w <= 200:
            growing = True
    explore_button.configure(width = pulse_w)
    app.after(20,pulse)
pulse()

# main page
bg = customtkinter.CTkImage(light_image=Image.open("main_frame_.png"),dark_image=Image.open("main_frame_.png"),size=(390,833))
main_bg_label = customtkinter.CTkLabel(main_frame,image=bg,text="")
main_bg_label.place(relx = 0,rely = 0,relwidth =1,)

# card
card = customtkinter.CTkFrame(main_frame,fg_color="transparent")
card.grid(row =2,column = 0 ,columnspan = 2 , padx= 15,pady=15,sticky = "ew")
card.grid_columnconfigure((0,1),weight=1,uniform="stats")
card.grid_rowconfigure((2, 3, 4, 5), weight=1, uniform="rows")
card.grid(row=2, column=0, columnspan=2, padx=15, pady=15, sticky="nsew")
card.grid_remove()
# card background
card_bg = customtkinter.CTkImage(
light_image=Image.open("main_frame_.png"),
dark_image=Image.open("main_frame_.png"),
size=(390, 700)                         
)
card_bg_label = customtkinter.CTkLabel(card,image=card_bg,text="")
card_bg_label.place(relx = 0, rely = 0, relheight = 1, relwidth = 1)
#Location

location_label = customtkinter.CTkLabel(
    card, text="",image=None,fg_color="#1e293b",compound="right",
    font=customtkinter.CTkFont(family="Arial", size=22, weight="bold"),
    text_color="white"
)
location_label.grid(row=0, column=0, columnspan=2, pady=(20, 10))

#Temperatures
temp_label = customtkinter.CTkLabel(card,text="",text_color="white",font=customtkinter.CTkFont(family="Aerial",size=46,weight="bold"),fg_color="#1e293b")
temp_label.grid(row=1, column=0, columnspan=2, pady=20)


# condition colors

conditions_stat = customtkinter.CTkFrame(card,fg_color="#1e293b",corner_radius=10)
conditions_stat.grid(row = 5 ,column = 1 ,padx = 8 , pady = 8,sticky = "nsew")
caption_conditions = customtkinter.CTkLabel(conditions_stat,text = "Atmosphere",font=customtkinter.CTkFont(size=10),text_color = "grey")
caption_conditions.grid(row = 0 , column = 0)
conditions_value = customtkinter.CTkLabel(conditions_stat,text="",font=customtkinter.CTkFont(size=16,weight="bold"))
conditions_value.grid(row = 1 , column = 0)

#Max Temperature
temp_max_stat = customtkinter.CTkFrame(card,fg_color="#1e293b",corner_radius=10)
temp_max_stat.grid(row=2, column=0, padx=8, pady=8, sticky="nsew")
caption_tempmax =customtkinter.CTkLabel(temp_max_stat,text="MAX TEMPERATURE",font=customtkinter.CTkFont(size=10),text_color="gray")
caption_tempmax.grid(row = 0 , column = 0)
temp_max_value = customtkinter.CTkLabel(temp_max_stat,text="",font=customtkinter.CTkFont(size=16,weight="bold"))
temp_max_value.grid(row = 1 ,column = 0)

#Min Temperature
temp_min_stat = customtkinter.CTkFrame(card,fg_color="#1e293b",corner_radius=10)
temp_min_stat.grid(row=2, column=1, padx=8, pady=8, sticky="nsew")
caption_tempmin =customtkinter.CTkLabel(temp_min_stat,text="MIN TEMPERATURE",font=customtkinter.CTkFont(size=10),text_color="gray")
caption_tempmin.grid(row = 0 , column = 0)
temp_min_value = customtkinter.CTkLabel(temp_min_stat,text="",font=customtkinter.CTkFont(size=16,weight="bold"))
temp_min_value.grid(row=1,column = 0)

#Humidity
humidity_stat = customtkinter.CTkFrame(card,fg_color="#1e293b",corner_radius=10)
humidity_stat.grid(row=3, column=0, padx=8, pady=8, sticky="nsew")
caption_humidity =customtkinter.CTkLabel(humidity_stat,text="HUMIDITY",font=customtkinter.CTkFont(size=10),text_color="gray")
caption_humidity.grid(row = 0 , column = 0)
humidity_value = customtkinter.CTkLabel(humidity_stat,text="",font=customtkinter.CTkFont(size=16,weight="bold"))
humidity_value.grid(row = 1,column = 0)

#Description(Sky)
description_stat = customtkinter.CTkFrame(card,fg_color="#1e293b",corner_radius=10)
description_stat.grid(row=3, column = 1, padx=8, pady=8, sticky="nsew")
caption_description =customtkinter.CTkLabel(description_stat,text="SKY",font=customtkinter.CTkFont(size=10),text_color="gray")
caption_description.grid(row = 0 , column = 0)
description_value = customtkinter.CTkLabel(description_stat,text="",font=customtkinter.CTkFont(size=16,weight="bold"))
description_value.grid(row=1,column = 0)

#Wind speed
wind_stat = customtkinter.CTkFrame(card ,fg_color="#1e293b",corner_radius=10)
wind_stat.grid(row = 4,column = 0,padx =8,pady =8,sticky = "nsew")
caption_wind_speed =customtkinter.CTkLabel(wind_stat,text="WIND SPEED",font=customtkinter.CTkFont(size=10),text_color="gray")
caption_wind_speed.grid(row = 0 , column = 0)
wind_value = customtkinter.CTkLabel(wind_stat,text="",font=customtkinter.CTkFont(size=16,weight="bold"))
wind_value.grid(row = 1 ,column = 0)

#Wind direction
direction_stat = customtkinter.CTkFrame(card,fg_color="#1e293b",corner_radius=10)
direction_stat.grid(row = 4,column = 1,padx =8,pady = 8,sticky = "nsew")
caption_wind_direction =customtkinter.CTkLabel(direction_stat,text="WIND DIRECTION",font=customtkinter.CTkFont(size=10),text_color="gray")
caption_wind_direction.grid(row = 0 , column = 0)
direction_value = customtkinter.CTkLabel(direction_stat,text="",font=customtkinter.CTkFont(size=16,weight="bold"))
direction_value.grid(row = 1,column = 0)

#AQI
aqi_stat = customtkinter.CTkFrame(card,fg_color="#1e293b",corner_radius=10)
aqi_stat.grid(row = 5,column = 0,padx =8,pady = 8,sticky = "nsew")
caption_aqi =customtkinter.CTkLabel(aqi_stat,text="AQI",font=customtkinter.CTkFont(size=10),text_color="gray")
caption_aqi.grid(row = 0 , column = 0)
aqi_value = customtkinter.CTkLabel(aqi_stat,text="",font=customtkinter.CTkFont(size=16,weight="bold"))
aqi_value.grid(row = 1 , column = 0)
#Error
error_label = customtkinter.CTkLabel(main_frame, text="", text_color="white",
    font=customtkinter.CTkFont(size=14, weight="bold"))
error_label.grid(row=3, column=0, columnspan=2, pady=10)
# User input
city_enter = customtkinter.CTkEntry(main_frame,placeholder_text="Enter location",height=40,corner_radius=0,
fg_color="#1a1a2e",border_color="#3a4d63",border_width=1)
city_enter.grid(row=0, column=0, sticky="ew", padx=(20, 5), pady=15)
suggestion_frame = customtkinter.CTkFrame(main_frame, fg_color="#1a1a2e", corner_radius=8)
city_enter.bind("<KeyRelease>", update_suggestions)
city_enter.bind("<Return>", lambda event: get_weather()) 
button = customtkinter.CTkButton(main_frame, text="Search",command=get_weather,height=40,corner_radius=0
)
button.grid(row = 0,column =1,padx =(5,20),pady = 20)
# greeting block
hour  = datetime.now().hour
if hour < 12:
    greeting = "Good Morning"
elif hour < 17:
    greeting = "Good Afternoon"
else:
    greeting = "Good Evening"
today = datetime.now().strftime("%a, %b %d")
greeting_card = customtkinter.CTkFrame(main_frame,fg_color="#1a1a2e",corner_radius=15)
greeting_card.grid(row = 1 ,column = 0,columnspan = 2, padx = 20,pady = 20, sticky = "ew")
greeting_label = customtkinter.CTkLabel(greeting_card,text=f"{greeting} ' {today}",fg_color="transparent",text_color="white",font=customtkinter.CTkFont(size=20,weight="bold"))
greeting_label.pack(padx = 20 , pady = 12)
greeting_label.lift()

# rgb for search button
def lerp_color(c1,c2,t):
    r = max(0,min(255,int(c1[0] + (c2[0]-c1[0]) * t)))
    g = max(0,min(255,int(c1[1] + (c2[1]-c1[1]) * t)))
    b = max(0,min(255,int(c1[2] + (c2[2]-c1[2]) * t)))
    return f"#{r:02x}{g:02x}{b:02x}"
glow_t = 0
glow_dir = 1
def glow():
    global glow_t,glow_dir
    glow_t += 0.02 * glow_dir
    glow_t = max(0,min(1,glow_t))
    if glow_t >= 1 : glow_dir = -1
    elif glow_t <= 0 : glow_dir = 1
    button.configure(fg_color=lerp_color((91, 181, 232), (46, 134, 193), glow_t))
    app.after(30,glow)
glow()
#Start
cover_frame.pack(fill="both",expand = True)
app.mainloop()
