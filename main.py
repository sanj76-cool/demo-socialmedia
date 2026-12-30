import streamlit as st
from supabase import create_client

st.set_page_config(page_title="Orbit", page_icon="🌙", layout="centered")

st.markdown(
    """
    <style>
    :root {
        color-scheme: light;
    }

    [data-testid="stAppViewContainer"] {
        background: #ffffff;
        color: #111111;
    }

    [data-testid="stSidebar"] {
        background: #f3f0ff;
        color: #111111;
    }

    .stApp p,
    .stApp span,
    .stApp label,
    .stApp h1,
    .stApp h2,
    .stApp h3,
    .stApp li,
    [data-testid="stMarkdownContainer"] {
        color: #111111 !important;
    }

    .stApp textarea,
    .stApp input {
        color: #111111 !important;
        background: #ffffff !important;
    }

    .stApp textarea::placeholder,
    .stApp input::placeholder {
        color: #555555 !important;
        opacity: 1;
    }

        .stApp button {
        background-color: #eeeeee !important;
        color: #111111 !important;
        border: 1px solid #cccccc !important;
    }

    .stApp button[kind="primary"] {
        background-color: #6546d5 !important;
        color: #ffffff !important;
        border: none !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

supabase = create_client(
    st.secrets["supabase"]["url"],
    st.secrets["supabase"]["anon_key"],
)

if "orbit_user" not in st.session_state:
    st.session_state.orbit_user = None

if st.session_state.orbit_user is None:
    st.title("Welcome to Orbit")
    mode = st.radio("Choose an option", ["Sign in", "Create account"])

    with st.form("auth_form"):
        username = ""
        if mode == "Create account":
            username = st.text_input("Username")
        email = st.text_input("Email")
        password = st.text_input("Password", type="password")
        submit = st.form_submit_button(mode, type="primary")

    if submit:
        try:
            if mode == "Create account":
                if not username.strip():
                    st.error("Enter a username.")
                    st.stop()
                if len(password) < 8:
                    st.error("Use a password with at least 8 characters.")
                    st.stop()

                result = supabase.auth.sign_up({
                    "email": email,
                    "password": password,
                    "options": {"data": {"username": username.strip()}},
                })

                if result.session is None:
                    st.success("Check your email to confirm your account, then sign in.")
                else:
                    st.session_state.orbit_user = {
                        "id": result.user.id,
                        "email": result.user.email,
                    }
                    st.rerun()
            else:
                result = supabase.auth.sign_in_with_password({
                    "email": email,
                    "password": password,
                })
                st.session_state.orbit_user = {
                    "id": result.user.id,
                    "email": result.user.email,
                }
                st.rerun()
        except Exception:
            st.error("Could not sign in or create the account. Check your details and Supabase setup.")

    st.stop()

st.sidebar.write(f"Signed in: {st.session_state.orbit_user['email']}")
if st.sidebar.button("Sign out"):
    st.session_state.orbit_user = None
    st.rerun()

# Demo posts live only in this browser session.
if "posts" not in st.session_state:
    st.session_state.posts = [
        {
            "id": "jamie",
            "author": "Jamie Moss · Art Club",
            "text": "Tiny sketchbook tour ✏️ What should I draw next?",
            "media": None,
            "likes": 128,
        },
        {
            "id": "sam",
            "author": "Sam Kim · Music Makers",
            "text": "A little behind-the-scenes from today's creative session.",
            "media": None,
            "likes": 86,
        },
    ]

with st.sidebar:
    st.title("🌙 orbit")
    st.caption("A community space for creators and their audiences.")
    st.divider()
    st.subheader("Teen safety preview")
    st.write("Only mutuals can message. Teens approve every call.")
    st.caption("These are design notes, not active safety protections.")

st.title("Home")
st.info(
    "**A kinder corner of the internet.** "
    "See something concerning? Report it to help your community."
)

st.subheader("Share with your community")

with st.form("create_post", clear_on_submit=True):
    post_text = st.text_area("Write a post", max_chars=500)
    uploaded_file = st.file_uploader(
        "Add a photo or video",
        type=["png", "jpg", "jpeg", "gif", "mp4", "mov", "webm"],
    )
    submitted = st.form_submit_button("Share post", type="primary")

if submitted:
    text = post_text.strip()

    if not text and uploaded_file is None:
        st.warning("Write a post or choose a photo or video first.")
    elif uploaded_file is not None and uploaded_file.size > 50 * 1024 * 1024:
        st.error("This demo supports files up to 50 MB.")
    else:
        media = None
        if uploaded_file is not None:
            media = {
                "name": uploaded_file.name,
                "type": uploaded_file.type,
                "bytes": uploaded_file.getvalue(),
            }

        st.session_state.posts.insert(
            0,
            {
                "id": f"post-{len(st.session_state.posts)}-{uploaded_file.name if uploaded_file else 'text'}",
                "author": "Alex Rivera · Your community",
                "text": text,
                "media": media,
                "likes": 0,
            },
        )
        st.success("Your post was added to this session's feed.")

st.divider()
st.subheader("Your feed")

for post in st.session_state.posts:
    with st.container(border=True):
        st.markdown(f"**{post['author']}**")
        if post["text"]:
            st.write(post["text"])

        media = post["media"]
        if media:
            if media["type"].startswith("video/"):
                st.video(media["bytes"])
            else:
                st.image(media["bytes"], use_container_width=True)

        left, middle, right = st.columns([1, 1, 2])

        with left:
            if st.button(f"♡ {post['likes']}", key=f"like-{post['id']}"):
                post["likes"] += 1
                st.rerun()

        with middle:
            if st.button("Report", key=f"report-{post['id']}"):
                st.warning(
                    "Reporting is a preview only; reports are not sent anywhere."
                )

st.divider()
st.subheader("Video hangout")
st.write("Start a video hangout with your community.")
if st.button("Start a call"):
    st.info("Video calling is not connected in this demo.")

st.caption(
    "Prototype only: posts and uploads are temporary. "
    "There is no login, age verification, moderation, or real messaging/calling."
)
