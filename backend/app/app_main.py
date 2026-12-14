from fastapi import FastAPI
from router import health_rt

app=FastAPI()


app.include_router(health_rt.router)



if __name__=='__main__':
    import uvicorn
    uvicorn.run(app,host="127.0.0.1",port=8000)
    