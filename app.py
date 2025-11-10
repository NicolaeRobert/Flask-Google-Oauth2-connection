from flask import Flask, redirect, render_template, session, request
from google_auth_oauthlib.flow import Flow
from dotenv import load_dotenv
import os
import requests

load_dotenv()

app=Flask(__name__)
app.secret_key="mikey"

os.environ["OAUTHLIB_INSECURE_TRANSPORT"]="1"

client_config={
    "web":{
        "client_id":os.getenv("client_id"),
        "project_id":"flask-test1-477611",
        "auth_uri":"https://accounts.google.com/o/oauth2/auth",
        "token_uri":"https://oauth2.googleapis.com/token",
        "auth_provider_x509_cert_url":"https://www.googleapis.com/oauth2/v1/certs",
        "client_secret":os.getenv("client_secret"),
        "redirect_uris":["http://127.0.0.1:5000/callback"]
        }
}

@app.route("/")
def home():
    return render_template('index.html')

@app.route("/redirect_google")
def redirect_google():

    flow=Flow.from_client_config(
        client_config=client_config,
        scopes=["openid","https://www.googleapis.com/auth/userinfo.email","https://www.googleapis.com/auth/userinfo.profile"],
        redirect_uri="http://127.0.0.1:5000/callback"
    )

    authorization_url,state=flow.authorization_url()
    session["state"]=state
    
    return redirect(authorization_url)

@app.route("/callback")
def callback():
    flow=Flow.from_client_config(
        client_config=client_config,
        scopes=["openid","https://www.googleapis.com/auth/userinfo.email","https://www.googleapis.com/auth/userinfo.profile"],
        redirect_uri="http://127.0.0.1:5000/callback",
        state=session["state"]
    )

    try:
        flow.fetch_token(authorization_response=request.url)
    except:
        return render_template("error.html")
    
    credentials=flow.credentials

    token=credentials.token

    info_user=requests.get(
        "https://openidconnect.googleapis.com/v1/userinfo",
        headers={"Authorization": f"Bearer {token}"}
    ).json()

    return render_template("show_credentials.html",google_id=info_user["sub"],email=info_user["email"],name=info_user["name"],family_name=info_user["family_name"],given_name=info_user["given_name"])


if __name__=="__main__":
    app.run(debug=True)
