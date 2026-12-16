<a id="udemate"></a>
[![Dev][dev-shield]][dev-url]
[![LinkedIn][linkedin-shield]][linkedin-url]
[![Peerlist][peerlist-shield]][peerlist-url]
[![X][x-shield]][x-url]

<!-- PROJECT LOGO -->
<br />
<div align="center">
  <a href="https://github.com/muhammadazzazy/udemate">
    <img src="./assets/images/udemate-logo.png" alt="Udemate Logo" width="250" height="250" >
  </a>
</div>

  <h3 align="center">Udemate</h3>

  <p align="center">
    Udemy automation, supercharged
    <br />
    <a href="https://github.com/muhammadazzazy/udemate"><strong>Explore the docs »</strong></a>
    <br />
    <br />
    <!-- <a href="https://github.com/muhammadazzazy/udemate">View Demo</a>
    &middot; -->
    <a href="https://github.com/muhammadazzazy/udemate/issues/new?labels=bug&template=bug-report---.md">Report Bug</a>
    &middot;
    <a href="https://github.com/muhammadazzazy/udemate/issues/new?labels=enhancement&template=feature-request---.md">Request Feature</a>
  </p>
</div>

<!-- PROJECT SHIELDS -->
<!--
*** I'm using markdown "reference style" links for readability.
*** Reference links are enclosed in brackets [ ] instead of parentheses ( ).
*** See the bottom of this document for the declaration of the reference variables
*** for contributors-url, forks-url, etc. This is an optional, concise syntax you may use.
*** https://www.markdownguide.org/basic-syntax/#reference-style-links
-->

<!-- TABLE OF CONTENTS -->
<details>
  <summary>Table of Contents</summary>
  <ol>
    <li>
      <a href="#about-the-project">About the Project</a>
      <ul>
        <li><a href="#built-with">Built With</a></li>
      </ul>
    </li>
    <li>
      <a href="#getting-started">Getting Started</a>
      <ul>
        <li><a href="#prerequisites">Prerequisites</a>
        <ul>
          <li><a href="#reddit-client-setup">Reddit Client Setup</a></li>
          <li><a href="#telegram-api-setup">Telegram API Setup</a></li>
          <li><a href="#gmail-client-setup">Gmail Client Setup</a></li>
        </ul>
        </li>
        <li><a href="#installation">Installation</a></li>
      </ul>
    </li>
    <li><a href="#roadmap">Roadmap</a></li>
    <li><a href="#contributing">Contributing</a></li>
    <li><a href="#license">License</a></li>
    <li><a href="#contact">Contact</a></li>
    <li><a href="#acknowledgments">Acknowledgments</a></li>
  </ol>
</details>

<!-- ABOUT THE PROJECT -->

## About the Project

An automation tool that reads Reddit posts from various relevant subreddits ([r/udemyfreebies](https://www.reddit.com/r/udemyfreebies/), [r/udemyfreeebies](https://www.reddit.com/r/udemyfreeebies/), and [r/udemyfreecourses](https://www.reddit.com/r/udemyfreecourses/)), sifts through messages in a couple of Telegram channels ([@udemylive](https://t.me/udemylive) and [@udemyoffer](https://t.me/udemyoffer)), extracts intermediary links from Reddit posts and Telegram messages, converts them into Udemy links with coupons, and automates the enrollment process into free Udemy courses.

The headless-mode demo shows Udemate extracting intermediary links from Reddit and Telegram, then converting them into Udemy course links.

<img src="./assets/images/udemate-headless-demo.gif" width="1280" alt="Udemate Headless Demo">

The GUI-mode demo shows Udemate automatically enrolling in free Udemy courses and skipping paid courses.

<img src="./assets/images/udemate-gui-demo.gif" width="1280" alt="Udemate GUI Demo">

### Built With

- [![Python][Python]][Python-url]
- [![PRAW][PRAW]][PRAW-url]
- [![Telethon][Telethon]][Telethon-url]
- <a href="https://github.com/ultrafunkamsterdam/undetected-chromedriver">
    <img src="https://avatars.githubusercontent.com/u/21027969?v=4" width="50" alt="undetected-chromedriver">
  </a>
- <a href="https://www.crummy.com/software/BeautifulSoup/">
      <img src="https://www.crummy.com/software/BeautifulSoup/10.1.jpg" width="50" alt="BeautifulSoup" />
  </a>

<!-- GETTING STARTED -->

## Getting Started

### Prerequisites

- [Python 3.14](https://www.python.org/downloads)

- A Chromium-based browser (sorted from best-supported to least):
  - [Brave Browser](https://brave.com/) is fully supported and recommended
  - [Google Chrome](https://www.google.com/chrome/) is fully supported

#### Reddit Client Setup

Create a Reddit client and get environment variables by following the steps shown below:

1. Visit [Third-party app authorizations](https://www.reddit.com/prefs/apps/)
2. Click on **create another app** button at the bottom
3. Set **name** to `Udemate`
4. Select **script**
5. Set **description** to an appropriate description (e.g. repo description)
6. Set **redirect uri** to `http://localhost:8080`

Reddit no longer allows the creation of applications without submitting a ticket request. You can learn more from [this post](https://www.reddit.com/r/redditdev/s/BvANpYtdc4) on [r/redditdev](https://www.reddit.com/r/redditdev). Read more about the [Reddit Responsible Builder Policy](https://support.reddithelp.com/hc/en-us/articles/42728983564564-Responsible-Builder-Policy).

#### Telegram API Setup

Configure the Telegram API and get environment variables by following the steps shown below:

1. Go to [mytelegram.org](https://my.telegram.org/)
2. Log in by entering your country code and phone number associated with your Telegram account and clicking on the **Sign in** button
3. Enter the confirmation (login) code sent on Telegram
4. Click on **Development Tools**
5. Click on **Create application** after doing the following:
   1. Enter `Udemate` as the **App title**
   2. Type in `udemate` in the **Short name** text input
   3. Enter `https://github.com/muhammadazzazy/udemate` as the **URL**.
   4. Select **Bot/Server** as the platform
6. Copy the **App** `api_id` and the **App** `api_hash` for future reference during [installation](#installation)

These credentials are optional and are only required when you want to scrape links from [Deelcart](https://deelcart.com) and [InventHigh](https://inventhigh.net). Keep your `api_hash` private and never commit it to the repository. When you first run headless mode, you will be required to enter your phone number and enter the login code in the terminal. This will generate a `udemate.session` file by default, which means that you no longer need to enter your phone number and the login code for subsequent runs. This file should be kept private and preserved between runs for a seamless experience.

#### Gmail Client Setup

The Udemy bot assumes your Udemy account is associated with a Google account. To configure your Google Cloud project, follow the steps shown below:

1. Go to [console.cloud.google.com](https://console.cloud.google.com)
2. Type _Credentials_ in the search bar
3. Click on **Credentials** from the search results
4. Click on **Configure consent screen**
5. Click on **Get started**
6. Enter `Udemate` in the **App name** text field and select your email in the **User support email** dropdown
7. Select **External** under **Audience**
8. Enter your email address under **Contact Information**
9. Tick the checkbox to agree to the [Google API Services: User Data Policy](https://developers.google.com/terms/api-services-user-data-policy)
10. Click on **Create**

Then, to generate the client secret JSON file required for automated login, follow the steps shown below:

1. Click on **Clients** on the sidebar
2. Select **Create client**
3. Select **Desktop app**
4. Set the name to `Udemate`
5. Click on **Create**
6. Download the client secret JSON file by clicking on **Download JSON**

> Download and store the client secret JSON file securely. If it is lost, you will need to generate a replacement. Never share the client secret with 3rd party services.

7. Create a folder called `sso` in the project directory and store `client_secret*.apps.googleusercontent.com.json` inside
8. Set the value of the `GMAIL_CLIENT_SECRET` environment variable to the path of the client secret JSON file or rename the JSON file to `client_secret.json`

> It might take 5 minutes to a few hours for the configuration settings to take effect.

### Installation

1. Clone the repo
   ```sh
   git clone https://github.com/muhammadazzazy/udemate.git
   ```
2. Navigate into the project directory
   ```sh
   cd udemate
   ```
3. Create a `.env.headless` file

   ```env
   # Reddit config
   # Required if you want to use the Reddit bot
   REDDIT_CLIENT_ID=""
   # Required if you want to use the Reddit bot
   REDDIT_CLIENT_SECRET=""
   # Default is 'script:Udemate:v1.0.0 (by u/kemitche)'
   REDDIT_USER_AGENT=""
   # Required if you want to use the Reddit bot and 2FA is not enabled
   REDDIT_PASSWORD=""
   # Required if you want to use the Reddit bot and 2FA is not enabled
   REDDIT_USERNAME=""
   # Default is 500, maximum is 1000
   UDEMY_FREEBIES_LIMIT=500
   UDEMY_FREEEBIES_LIMIT=500
   UDEMY_FREE_COURSES_LIMIT=500

   # Deelcart config
   DEELCART_RETRIES=3
   DEELCART_THREADS=2
   DEELCART_TIMEOUT=30

   # Easy Learning config
   EASY_LEARNING_RETRIES=3
   EASY_LEARNING_THREADS=10
   EASY_LEARNING_TIMEOUT=30

   # IDownloadCoupon config
   IDOWNLOADCOUPON_RETRIES=3
   IDOWNLOADCOUPON_THREADS=25
   IDOWNLOADCOUPON_TIMEOUT=30

   # InventHigh config
   INVENTHIGH_RETRIES=3
   INVENTHIGH_THREADS=2
   INVENTHIGH_TIMEOUT=30

   # Real Discount config
   REAL_DISCOUNT_RETRIES=3
   REAL_DISCOUNT_THREADS=1
   REAL_DISCOUNT_TIMEOUT=30

   # WebHelperApp config
   WEBHELPERAPP_RETRIES=3
   WEBHELPERAPP_THREADS=2
   WEBHELPERAPP_TIMEOUT=30

   # Telegram bot config
   # Local session filename (optional)
   TELEGRAM_SESSION_NAME="udemate"
   # Required if you want to use the Telegram bot
   TELEGRAM_API_ID=
   # Required if you want to use the Telegram bot
   TELEGRAM_API_HASH=""
   ```

4. Create a `.env.gui` file

   ```.env
   UDEMY_EMAIL=""
   UDEMY_RETRIES=3
   UDEMY_TIMEOUT=10

   GMAIL_CLIENT_SECRET=""
   ```

5. Create a `.env.shared` file

   ```.env
   DATA_DIR="./data"

   LOGS_DIR="./logs"

   # Uncomment one of the following lines to specify the user data directory for your browser.
   # USER_DATA_DIR="C:\\Users\\username\\AppData\\Local\\BraveSoftware\\Brave-Browser\\User Data\\Udemate"
   # USER_DATA_DIR="C:\\Users\\username\\AppData\\Local\\\\Google\\Chrome\\User Data\\Udemate"
   ```

6. Create a virtual environment

   ```sh
   # Windows
   python -m venv .venv

   # Linux
   python3 -m venv .venv
   ```

7. Activate the virtual environment

   ```sh
   # Windows
   .\.venv\Scripts\activate

   # Linux
   source .venv/bin/activate
   ```

8. Install dependencies

   ```sh
   pip install -r requirements.txt
   ```

9. Run the automation tool in headless mode to scrape intermediary links

   ```sh
   # Windows
   python .\src\main.py --mode headless

   # Linux
   python3 src/main.py --mode headless
   ```

10. Run the tool in GUI mode to automate course enrollment

    ```sh
    # Windows
    python .\src\main.py --mode gui

    # Linux
    python3 src/main.py --mode gui
    ```

## Roadmap

- [x] Implement environment variable parsing
- [x] Add `requirements.txt`
- [x] Implement refresh token authentication for the Reddit client
- [x] Add functionality to generate JSON files containing intermediary links grouped by hostname of intermediary website
- [x] Scrape intermediary links from the following websites:
  - [x] [Easy Learning](https://easylearn.ing)
  - [x] [Deelcart](https://deelcart.com) (formerly [Freewebcart](https://freewebcart.com))
  - [x] [IDownloadCoupon](https://idownloadcoupon.com)
  - [x] [InventHigh](https://inventhigh.com)
  - [x] [Real Discount](https://www.real.discount/)
  - [x] [WebHelperApp](https://webhelperapp.com)

- [x] Automate enrollment into Udemy courses
- [x] Cache processed Udemy links in `udemy.jsonl`
- [x] Transform codebase from standalone functions to class-based structure
- [x] Split driver into headless mode (for scraping) and GUI mode (for enrollment)
- [x] Add logging across modules
- [x] Support Reddit accounts without 2FA enabled
- [x] Add argument parsing for different modes (`headless`, `gui`, `hybrid`)
- [x] Improve performance of Udemy bot by skipping owned and paid courses
- [x] Migrate from Selenium webdriver to undetected-chromedriver to reduce detection by Cloudflare anti-bot checks
- [x] Standardize & dedupe intermediary links pre-crawl
- [x] Remove affiliate marketing parts from Udemy links before caching the URLs and automatic enrollment
- [x] Improve performance via per-domain concurrent spidering
- [x] Fix issue where the enrollment bot failed to detect the first button by considering both values of `data-purpose`: 'buy-this-course-button' and 'buy-now-button'
- [x] Support Google Chrome for converting intermediary links to Udemy links and automating course enrollment
- [x] Clean LinkSynergy links generated by IDownloadCoupon spider
- [x] Delete the user data directory before the GUI browser starts
- [x] Add threads to improve performance for the following intermediary spiders:
  - [x] Easy Learning
  - [x] IDownloadCoupon
  - [x] InventHigh
  - [x] WebHelperApp

- [x] Prevent GUI driver from starting when no new Udemy links are available
- [x] Fix enrollment issues in Udemy bot by checking substrings within the current URL
- [x] Enhance logging reliability (UTF-8 support for Windows)
- [x] Fix intermittent enrollment failures by implementing robust detection and clicking logic for Udemy **Enroll now** buttons
- [x] Extract multiple intermediary links from Reddit posts with markdown self-text
- [x] Support various subreddits including:
  - [x] [r/udemyfreebies](https://www.reddit.com/r/udemyfreebies/)
  - [x] [r/udemyfreeebies](https://www.reddit.com/r/udemyfreeebies/)
  - [x] [r/udemyfreecourses](https://www.reddit.com/r/udemyfreecourses/)

- [x] Improve Reddit scraping flexibility with per-subreddit limits
- [x] Automate Udemy login flow while detecting maximum resend attempts and maximum session count
- [x] Detect private, unavailable, and missing courses
- [x] Support free-course enrollment, including radio-button selection
- [x] Collect [Deelcart](https://deelcart.com) links from the Telegram channel [@udemylive](https://t.me/udemylive)
- [x] Fix `TimeoutException` when converting Deelcart links to Udemy links by selecting the `/redirect/` using the `href` attribute
- [x] Collect [InventHigh](https://inventhigh.net) links from the Telegram channel [@udemyoffer](https://t.me/udemyoffer)
- [x] Handle Udemy links collected from Reddit separately from intermediary links to avoid premature writes to `udemy.json`
- [x] Split scraping and enrollment logs in dedicated files
- [x] Cache owned courses in `owned.jsonl` and skip them to accelerate automatic enrollment

Historically, Reddit contained [Freewebcart](https://freewebcart.com) links, now branded as [Deelcart](https://deelcart.com), and [InventHigh](https://inventhigh.net) links. [Deelcart](https://deelcart.com) links are currently available through its Telegram channel [@udemylive](https://t.me/udemylive), while [InventHigh](https://inventhigh.net) links are available through its Telegram channel [@udemyoffer](https://t.me/udemyoffer). [Deelcart](https://deelcart.com) and [InventHigh](https://inventhigh.net) links are no longer available on Reddit. The Reddit client currently returns intermediary links from [IDownloadCoupon](https://idownloadcoupon.com) and [Real Discount](https://www.real.discount/).

See the [open issues](https://github.com/muhammadazzazy/udemate/issues) for a full list of proposed features (and known issues).

<p align="right">(<a href="#udemate">back to top</a>)</p>

<!-- CONTRIBUTING -->

## Contributing

Contributions are what make the open source community such an amazing place to learn, inspire, and create. Any contributions you make are **greatly appreciated**.

If you have a suggestion that would make this better, please fork the repo and create a pull request. You can also simply open an issue with the tag "enhancement".
Don't forget to give the project a star! Thanks again!

1. Fork the Project
2. Create your Feature Branch (`git checkout -b feature/AmazingFeature`)
3. Commit your Changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the Branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

<p align="right">(<a href="#udemate">back to top</a>)</p>

<!-- LICENSE -->

## License

Distributed under the GPLv3 License. See [LICENSE](LICENSE) for more information.

<p align="right">(<a href="#udemate">back to top</a>)</p>

<!-- CONTACT -->

## Contact

Muhammad Azzazy - [muhammad-azzazy@aucegypt.edu](mailto:muhammad-azzazy@aucegypt.edu)

Project Link: [https://github.com/muhammadazzazy/udemate](https://github.com/muhammadazzazy/udemate)

<p align="right">(<a href="#udemate">back to top</a>)</p>

<!-- ACKNOWLEDGMENTS -->

## Acknowledgments

- [Choose an Open Source License](https://choosealicense.com)
- [Figma](https://figma.com)
- [FFmpeg](https://www.ffmpeg.org/)
- [Img Shields](https://shields.io)
- [OBS Studio](https://obsproject.com/)
- [Pylint](https://www.pylint.org/)
- [Ruff](https://github.com/astral-sh/ruff)

<!-- MARKDOWN LINKS & IMAGES -->
<!-- https://www.markdownguide.org/basic-syntax/#reference-style-links -->

[dev-shield]: https://img.shields.io/badge/DEV-000000?style=for-the-badge&logo=linkedin&logoColor=white
[dev-url]: https://dev.to/muhammadazzazy
[linkedin-shield]: https://img.shields.io/badge/LinkedIn-0A66C2?style=for-the-badge&logo=linkedin&logoColor=white
[linkedin-url]: https://www.linkedin.com/in/muhammad-azzazy
[peerlist-shield]: https://img.shields.io/badge/Peerlist-00AA6C?style=for-the-badge&logo=peerlist&logoColor=white
[peerlist-url]: https://peerlist.io/muhammadazzazy
[x-shield]: https://img.shields.io/badge/X-000000?style=for-the-badge&logo=x&logoColor=white
[x-url]: https://x.com/Muhamma28153589
[Python]: https://img.shields.io/badge/python-FFE873?style=for-the-badge&logo=python
[Python-url]: https://python.org
[PRAW]: https://avatars.githubusercontent.com/u/1696888?s=50&v=4
[PRAW-url]: https://github.com/praw-dev/praw
[Telethon-url]: https://github.com/LonamiWebs/Telethon
[Telethon]: https://avatars.githubusercontent.com/u/9887454?s=50&v=4
