# Catapult: Principles of Flight glider game (Firebase version)

Students scan a QR code, type their name and play. They don't need an account or a Claude login.
The instructor creates a room protected by a PIN, then projects the control tower.

## One-time setup (about 10 minutes, free Spark plan)

1. Go to <https://console.firebase.google.com>, click **Create a project** and give it any name, e.g. `catapult-class`. Google Analytics isn't needed.
2. **Build → Authentication → Get started → Sign-in method → Anonymous → Enable.**
3. **Build → Realtime Database → Create database.** Pick a location near you (e.g. *Belgium, europe-west1*) and choose **Start in locked mode**.
4. **Project settings (gear icon) → General → Your apps → Web (`</>`).** Register an app (no hosting checkbox is needed) and copy the `firebaseConfig` values into `firebase-config.js`, then run `python3 build.py`. The build puts them inside `public/index.html`:
   ```js
   window.FIREBASE_CONFIG = {
     apiKey: "AIza…",
     authDomain: "catapult-class.firebaseapp.com",
     databaseURL: "https://catapult-class-default-rtdb.europe-west1.firebasedatabase.app",
     projectId: "catapult-class",
     appId: "1:…:web:…"
   };
   ```
   These values are not secret. They identify the project, and the database rules protect the data.
5. Deploy the game and its security rules from this folder (Node.js required):
   ```sh
   npm install -g firebase-tools
   firebase login
   firebase deploy --project catapult-class
   ```
   The game is now live at `https://catapult-class.web.app`.

   If you can't use the command line, open **Realtime Database → Rules**, paste the contents of `database.rules.json`, and click **Publish**. Then host the `public/` folder on any static host, such as Netlify Drop or GitHub Pages.

## In class

1. **Instructor:** open the site, then choose **I'm the instructor: create a room**. Pick a PIN and you get a room code such as `KTX-482`. This device becomes the control tower.
2. Click **QR** and project it. Students scan the code, type their name, and the game goes full screen.
   They can also open the site and type the room code.
3. The control tower runs the lesson: **Start practice** (3–10 min) → **Final** (one launch each, on the same field) → **Results**.
   **New round** keeps the room and clears the flights.
4. To use the control tower from another device, open the room link, tap **I'm the instructor** in the name box, and enter the PIN.

## What the rules enforce

- Each student can write only their own pilot entry.
- Only devices that know the room PIN can change the session or edit or retry other pilots.
- Nobody can read the PIN back.

## Files

| File | Purpose |
|---|---|
| `public/index.html` | The whole game, including your project's config: the only file to host |
| `database.rules.json` | Security rules |
| `firebase.json` | Hosting and rules deploy settings |

The free Spark plan allows 100 simultaneous connections and 1 GB stored, far more than a class of 20 needs.
