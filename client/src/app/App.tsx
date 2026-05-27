import { Navigate, Route, Routes } from "react-router-dom";

import { AppLayout } from "./layout/AppLayout";
import { RequireAuth } from "./providers/RequireAuth";
import { AttemptPage } from "../pages/AttemptPage";
import { LoginPage } from "../pages/LoginPage";
import { ResultDetailPage } from "../pages/ResultDetailPage";
import { ResultsPage } from "../pages/ResultsPage";
import { TestsPage } from "../pages/TestsPage";
import { TicketsPage } from "../pages/TicketsPage";

export function App() {
  return (
    <Routes>
      <Route path="/login" element={<LoginPage />} />
      <Route element={<RequireAuth />}>
        <Route element={<AppLayout />}>
          <Route index element={<Navigate to="/tests" replace />} />
          <Route path="/tests" element={<TestsPage />} />
          <Route path="/tests/:testId/tickets" element={<TicketsPage />} />
          <Route path="/attempts/:attemptId" element={<AttemptPage />} />
          <Route path="/results" element={<ResultsPage />} />
          <Route path="/results/:resultId" element={<ResultDetailPage />} />
        </Route>
      </Route>
      <Route path="*" element={<Navigate to="/tests" replace />} />
    </Routes>
  );
}
