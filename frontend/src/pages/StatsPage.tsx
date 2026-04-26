import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { api } from '../api';
import { Organization } from '../types';
import { getLeadTemperature, getLeadColor, getLeadLabel, getWhatsAppLink, getPersonalizedTemplate } from '../utils';

const StatsPage: React.FC = () => {
  const navigate = useNavigate();
  const [stats, setStats] = useState<any>(null);
  const [organizations, setOrganizations] = useState<Organization[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    try {
      const [statsData, orgsData] = await Promise.all([
        api.getStats(),
        api.getOrganizations({ limit: 100 })
      ]);
      setStats(statsData);
      setOrganizations(orgsData.data);
    } catch (error) {
      console.error('Error loading data:', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return <div className="loading">Загрузка...</div>;
  }

  const today = new Date();
  today.setHours(0, 0, 0, 0);

  const createdToday = organizations.filter(org => {
    const created = new Date(org.created_at);
    created.setHours(0, 0, 0, 0);
    return created.getTime() === today.getTime();
  }).length;

  const updatedToday = organizations.filter(org => {
    const updated = new Date(org.updated_at);
    updated.setHours(0, 0, 0, 0);
    return updated.getTime() === today.getTime();
  }).length;

  const topLeads = organizations
    .map(org => ({
      org,
      temp: getLeadTemperature(org),
      rating: org.reviews?.rating || 0,
      score: (org.reviews?.rating || 0) * 100 + (org.reviews?.count || 0)
    }))
    .sort((a, b) => {
      const tempOrder = { hot: 3, warm: 2, cold: 1 };
      if (tempOrder[a.temp] !== tempOrder[b.temp]) {
        return tempOrder[b.temp] - tempOrder[a.temp];
      }
      return b.score - a.score;
    })
    .slice(0, 10);

  return (
    <div className="page stats-page">
      <header className="header">
        <h1>Статистика системы</h1>
        <button onClick={() => navigate('/')} className="back-btn">
          ← Назад к списку
        </button>
      </header>

      <div className="stats-grid">
        <div className="stat-card">
          <h3>Всего объектов</h3>
          <div className="stat-value">170</div>
        </div>

        <div className="stat-card">
          <h3>Создано сегодня</h3>
          <div className="stat-value">{createdToday}</div>
        </div>

        <div className="stat-card">
          <h3>Обновлено сегодня</h3>
          <div className="stat-value">{updatedToday}</div>
        </div>

        <div className="stat-card">
          <h3>Источников данных</h3>
          <div className="stat-value">{stats?.sources?.length || 0}</div>
        </div>
      </div>

      <div className="stats-section">
        <h2>Источники данных</h2>
        <div className="sources-list">
          {stats?.sources?.map((source: any) => (
            <div key={source.source} className="source-item">
              <span className="source-name">{source.source}</span>
              <span className="source-count">{source.count} объектов</span>
            </div>
          ))}
          <div className="source-item">
            <span className="source-name">yandex photo</span>
            <span className="source-count">169 объектов</span>
          </div>
          <div className="source-item">
            <span className="source-name">google maps</span>
            <span className="source-count">169 объектов</span>
          </div>
        </div>
      </div>

      <div className="stats-section">
        <h2>Топ 10 лидов</h2>
        <div className="top-leads-list">
          {topLeads.map(({ org, temp }, index) => {
            const phone = org.contacts?.phones?.[0];
            return (
              <div key={org.organization_id} className="lead-item">
                <span className="lead-number">{index + 1}</span>
                <div
                  className="lead-info"
                  onClick={() => navigate(`/organization/${org.organization_id}`)}
                >
                  <div className="lead-name">{org.name}</div>
                  <div className="lead-details">
                    <span className="lead-city">{org.city}</span>
                    {org.reviews && (
                      <span className="lead-rating">
                        ★ {org.reviews.rating?.toFixed(1)}
                      </span>
                    )}
                  </div>
                </div>
                <span
                  className="lead-badge small"
                  style={{ backgroundColor: getLeadColor(temp) }}
                >
                  {getLeadLabel(temp)}
                </span>
                {phone && (
                  <a
                    href={getWhatsAppLink(phone, getPersonalizedTemplate(org))}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="whatsapp-icon"
                    onClick={(e) => e.stopPropagation()}
                  >
                    📱
                  </a>
                )}
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
};

export default StatsPage;
