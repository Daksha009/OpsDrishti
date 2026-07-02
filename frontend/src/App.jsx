/**
 * OpsDrishti — Main Application with Routing.
 */

import { BrowserRouter, Routes, Route } from 'react-router-dom';
import MainLayout from './layouts/MainLayout';
import DashboardPage from './features/dashboard/DashboardPage';
import ChatPage from './features/chat/ChatPage';
import AnalyzerPage from './features/analyzer/AnalyzerPage';
import GeneratorPage from './features/generator/GeneratorPage';
import './index.css';

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<MainLayout />}>
          <Route index element={<DashboardPage />} />
          <Route path="chat" element={<ChatPage />} />
          <Route path="analyzer" element={<AnalyzerPage />} />
          <Route path="generator" element={<GeneratorPage />} />
        </Route>
      </Routes>
    </BrowserRouter>
  );
}
