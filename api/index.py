
import logging

import phonenumbers
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from phonenumbers.phonenumberutil import NumberParseException

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="OSINT Phone Number API",
    description="Phone number metadata lookup API",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["GET"],
    allow_headers=["*"],
)


def normalize_and_validate(number_str: str):
    try:
        parsed = phonenumbers.parse(number_str, None)

        if not phonenumbers.is_valid_number(parsed):
            raise HTTPException(
                status_code=400,
                detail="Invalid phone number"
            )

        return parsed

    except NumberParseException:
        raise HTTPException(
            status_code=400,
            detail="Invalid phone number format. Use international format."
        )


@app.get("/")
async def root():
    return {
        "message": "OSINT Phone Number API is running",
        "docs": "/docs",
        "ping": "/ping"
    }


@app.get("/ping")
async def ping():
    return {"status": "ok"}


@app.get("/v1/lookup")
async def lookup_number(number_str: str):
    try:
        parsed = normalize_and_validate(number_str)

        timezones = phonenumbers.time_zones_for_number(parsed)

        data = {
            "raw_input": number_str,
            "country_code": str(parsed.country_code),
            "national_number": str(parsed.national_number),
            "is_valid": phonenumbers.is_valid_number(parsed),
            "is_possible_number": phonenumbers.is_possible_number(parsed),
            "line_type": phonenumbers.phone_number_type(parsed).name,
            "carrier": "N/A",
            "timezone": list(timezones),
            "source": "Libphonenumber"
        }

        logger.info("Successful lookup")
        return data

    except HTTPException:
        raise

    except Exception:
        logger.exception("Unexpected lookup error")
        raise HTTPException(
            status_code=500,
            detail="Internal Server Error"
        )
