import { Link, NavLink, Outlet } from "react-router-dom";

import { useAuth } from "../../features/auth/model/AuthProvider";
import { Button } from "../../shared/ui/Button";

export function AppLayout() {
  const { user, logout } = useAuth();

  return (
    <div className="app-shell">
      <header className="topbar">
        <Link className="brand" to="/tests">
          Электробезопасность
        </Link>
        <nav className="nav">
          <NavLink to="/tests">Тесты</NavLink>
          <NavLink to="/results">Результаты</NavLink>
        </nav>
        <div className="userbar">
          {user ? <span>{user.fullName ?? user.username}</span> : null}
          {user ? (
            <Button type="button" variant="secondary" onClick={() => void logout()}>
              Выйти
            </Button>
          ) : null}
        </div>
      </header>
      <main className="page">
        <Outlet />
      </main>
    </div>
  );
}
