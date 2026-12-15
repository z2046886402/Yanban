from fastapi import FastAPI
from router import ai_search_rt, rag_rt

app=FastAPI()



app.include_router(ai_search_rt.router)
app.include_router(rag_rt.router)

if __name__=='__main__':
    import uvicorn
    uvicorn.run(app,host="127.0.0.1",port=8000)
    