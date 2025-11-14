from fastapi import FastAPI
from update_playlist import main
import asyncio

app = FastAPI()

async def background_task():
    while True:
        try:
            main()
        except Exception as e:
            print("Error updating playlist:", e)
        await asyncio.sleep(10)  

@app.on_event("startup")
async def startup_event():
    asyncio.create_task(background_task())

@app.get("/")
def root():
    return {"message": "Spotify Playlist API is running"}

@app.get("/update_playlist")
def update():
    try:
        result = main()
        return {"status": "success", "details": result}
    except Exception as e:
        return {"status": "error", "details": str(e)}
