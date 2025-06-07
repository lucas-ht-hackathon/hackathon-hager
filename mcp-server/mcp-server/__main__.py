import contextlib
from fastapi import FastAPI

import test

@contextlib.asynccontextmanager
async def lifespan(_: FastAPI):
    async with contextlib.AsyncExitStack() as stack:
        await stack.enter_async_context(test.mcp.session_manager.run())
        yield


app = FastAPI(lifespan=lifespan)
app.mount("/test", test.mcp.streamable_http_app())

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, log_level="info")
