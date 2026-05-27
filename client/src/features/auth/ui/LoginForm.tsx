import { FormEvent, useState } from "react";
import { useNavigate } from "react-router-dom";

import { getApiError } from "../../../shared/api/client";
import { Button } from "../../../shared/ui/Button";
import { Field } from "../../../shared/ui/Field";
import { Notice } from "../../../shared/ui/Notice";
import { useAuth } from "../model/AuthProvider";

export function LoginForm() {
  const navigate = useNavigate();
  const { login } = useAuth();
  const [form, setForm] = useState({ login: "student", password: "password123" });
  const [error, setError] = useState<string | null>(null);
  const [isSubmitting, setIsSubmitting] = useState(false);

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setIsSubmitting(true);
    setError(null);

    try {
      await login(form);
      navigate("/tests", { replace: true });
    } catch (requestError) {
      setError(getApiError(requestError).message);
    } finally {
      setIsSubmitting(false);
    }
  }

  return (
    <form className="panel form-stack" onSubmit={handleSubmit}>
      <Field
        label="Логин"
        name="login"
        value={form.login}
        autoComplete="username"
        onChange={(event) => setForm((current) => ({ ...current, login: event.target.value }))}
      />
      <Field
        label="Пароль"
        name="password"
        type="password"
        value={form.password}
        autoComplete="current-password"
        onChange={(event) => setForm((current) => ({ ...current, password: event.target.value }))}
      />
      {error ? <Notice tone="error">{error}</Notice> : null}
      <Button type="submit" disabled={isSubmitting}>
        {isSubmitting ? "Вход..." : "Войти"}
      </Button>
    </form>
  );
}
