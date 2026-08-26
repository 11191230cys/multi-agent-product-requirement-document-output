import { Routes, Route, Navigate } from 'react-router-dom';
import Layout from './components/layout/Layout';
import { ChatPage } from './pages/ChatPage';
import { HistoryPage } from './pages/HistoryPage';

function App() {
  return (
    <Routes>
      <Route path="/" element={<Layout />}>
        <Route index element={<Navigate to="/chat" replace />} />
        <Route path="chat" element={<ChatPage />} />
        <Route path="history" element={<HistoryPage />} />
      </Route>
    </Routes>
  );
}

export default App;
