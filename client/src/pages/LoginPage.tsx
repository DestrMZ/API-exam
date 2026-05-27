import { Navigate } from "react-router-dom";

import { useAuth } from "../features/auth/model/AuthProvider";
import { LoginForm } from "../features/auth/ui/LoginForm";
import { Loader } from "../shared/ui/Loader";

export function LoginPage() {
  const { user, isLoading } = useAuth();

  if (isLoading) {
    return <Loader />;
  }

  if (user) {
    return <Navigate to="/tests" replace />;
  }

  return (
    <main className="auth-page">
      <section className="auth-copy">
        <p className="eyebrow">API exam</p>
        <h1>Аттестация по электробезопасности</h1>
        <p>Войдите, чтобы выбрать тест, пройти билет и посмотреть результаты.</p>
      </section>
      <LoginForm />
    </main>
  );
}
