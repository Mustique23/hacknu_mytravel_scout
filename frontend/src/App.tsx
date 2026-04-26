import React from 'react';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import OrganizationsListPage from './pages/OrganizationsListPage';
import OrganizationDetailPage from './pages/OrganizationDetailPage';
import StatsPage from './pages/StatsPage';
import './App.css';

const App: React.FC = () => {
  return (
    <Router>
      <Routes>
        <Route path="/" element={<OrganizationsListPage />} />
        <Route path="/organization/:id" element={<OrganizationDetailPage />} />
        <Route path="/stats" element={<StatsPage />} />
      </Routes>
    </Router>
  );
};

export default App;
