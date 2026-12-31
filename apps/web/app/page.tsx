import { SignIn } from "./sign-in";
import "./account.css";

export const metadata = { title: "Throwaway · Account" };

export default function Home() {
  return (
    <main>
      <header><span aria-hidden="true">T</span>Throwaway</header>
      <h1>Browser sign-in</h1>
      <SignIn />
      <footer>This session stays in your browser. Signing in here does not connect the desktop tray or enable synchronization.</footer>
    </main>
  );
}
