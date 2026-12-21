# Principles of Flight: classroom platform (Firebase version)

A 14-day course page with one interactive game per day.

- **Day 1, Catapult:** design a glider (chord, camber, thickness, purpose) and launch it.
- **Day 2, Lift & Drag:** fly a 3D light aircraft. Lift equation, C_L (angle of attack, camber, thickness), parasite and induced drag, missions and "predict before you see" questions. Units: kt·kg or m/s·N.
- **Day 3, Downwash & Aspect Ratio:** a 3D wind tunnel driven by a simplified lifting-line vortex model. Tip vortices, downwash and upwash, induced and effective angle of attack, induced drag, aspect-ratio comparison and a momentum view. Guided tour, challenges and projector.
- **Day 4, Design Trade-offs:** the instructor picks a mission (flying-school trainer, aerobatic, medium-range airliner like the A320/737, long-range airliner like the 747/A380, fighter-bomber, multirole fighter) and can change any requirement (take-off speed, cruise or top speed, climb rate, landing field, manoeuvrability, roll rate, range, wingspan, payload). Students design an aircraft of that class (light aircraft: wing area, aspect ratio, aerofoil, flaps, power, fuel, gear; jets: wing area, aspect ratio, sweep, aerofoil, high-lift, thrust, fuel) in a simple panel with an Advanced toggle. The left screen shows each requirement where it matters (range on a map around Athens, take-off and landing on a runway, climb over a ridge, cruise on a dial, turn and roll, wingspan at the gate), with a 3D model on a toggle, so students see that no design meets everything. Debrief with a trade-off table for the class.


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

The QR code always points to the site's home page. Students are sent to whichever day the instructor chose on the course page (**Send class here**), and they follow automatically when it changes.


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
| `public/index.html` | Course page: rooms, the 14 days, joining |
| `public/catapult.html` | Day 1 game |
| `public/lift.html` | Day 2 game |
| `public/downwash.html` | Day 3 game |
| `public/design.html` | Day 4 game |
| `src/`, `build.py` | Sources; run `python3 build.py` to rebuild `public/` |
| `database.rules.json` | Security rules |
| `firebase.json` | Hosting and rules deploy settings |

The free Spark plan allows 100 simultaneous connections and 1 GB stored, far more than a class of 20 needs.
