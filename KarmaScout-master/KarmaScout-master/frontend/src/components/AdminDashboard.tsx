import { useState, useEffect } from 'react';
import { Lead } from '@/components/LeadCard';
import { LeadDetailModal } from '@/components/LeadDetailModal';
import { LeadCardStack } from '@/components/LeadCardStack';
import { Header } from '@/components/Header';
import { useRouter } from 'next/navigation';
import { DashboardStatsCard } from './DashboardStatsCard';
import { RecentActivity } from './RecentActivity';
import { AdminSidebar } from './AdminSidebar';
import { LeadTable } from './LeadTable';
import { PlatformAnalytics } from './PlatformAnalytics';
import { SettingsPanel } from './SettingsPanel';

interface AdminDashboardProps {
  leads: Lead[];
  onDismiss: (id: string) => void;
  onView: (lead: Lead) => void;
  onAction: (id: string) => void;
  onRefresh: () => void;
  isLoading: boolean;
}

export function AdminDashboard({ 
  leads, 
  onDismiss, 
  onView, 
  onAction, 
  onRefresh, 
  isLoading 
}: AdminDashboardProps) {
  const [selectedLead, setSelectedLead] = useState<Lead | null>(null);
  const [isModalOpen, setIsModalOpen] = useState(false);
  const [activeTab, setActiveTab] = useState<'dashboard' | 'leads' | 'analytics' | 'settings'>('dashboard');
  const [filteredLeads, setFilteredLeads] = useState<Lead[]>(leads);
  const [searchQuery, setSearchQuery] = useState('');
  const [statusFilter, setStatusFilter] = useState<'all' | 'new' | 'dismissed' | 'actioned'>('all');
  const [platformFilter, setPlatformFilter] = useState<'all' | 'reddit' | 'hackernews' | 'lobste.rs'>('all');

  useEffect(() => {
    let filtered = [...leads];
    
    if (searchQuery) {
      filtered = filtered.filter(lead => 
        lead.title.toLowerCase().includes(searchQuery.toLowerCase()) ||
        lead.content.toLowerCase().includes(searchQuery.toLowerCase()) ||
        lead.author.toLowerCase().includes(searchQuery.toLowerCase())
      );
    }
    
    if (statusFilter !== 'all') {
      filtered = filtered.filter(lead => lead.status === statusFilter);
    }
    
    if (platformFilter !== 'all') {
      filtered = filtered.filter(lead => lead.platform === platformFilter);
    }
    
    setFilteredLeads(filtered);
  }, [leads, searchQuery, statusFilter, platformFilter]);

  const handleDismiss = (id: string) => {
    onDismiss(id);
  };

  const handleView = (lead: Lead) => {
    setSelectedLead(lead);
    setIsModalOpen(true);
  };

  const handleAction = (id: string) => {
    onAction(id);
  };

  const handleRefresh = () => {
    onRefresh();
  };

  const newLeadsCount = leads.filter(lead => lead.status === 'new').length;

  return (
    <div className="min-h-screen bg-gray-50">
      <Header leadsToday={newLeadsCount} />

      <main className="container mx-auto px-4 py-6">
        <div className="flex gap-6">
          <AdminSidebar activeTab={activeTab} setActiveTab={setActiveTab} />
          
          <div className="flex-1 min-w-0">
            {activeTab === 'dashboard' && (
              <div className="bg-white rounded-lg shadow-md p-6">
                <h2 className="text-2xl font-bold mb-6">Admin Dashboard</h2>
                
                <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4 mb-8">
                  <DashboardStatsCard 
                    title="Total Leads" 
                    value={leads.length.toLocaleString()}
                    color="blue"
                  />
                  <DashboardStatsCard 
                    title="New Leads" 
                    value={newLeadsCount.toLocaleString()}
                    color="green"
                  />
                  <DashboardStatsCard 
                    title="Actioned Leads" 
                    value={leads.filter(l => l.status === 'actioned').length.toLocaleString()}
                    color="purple"
                  />
                  <DashboardStatsCard 
                    title="API Usage" 
                    value="85%"
                    color="orange"
                  />
                </div>
                
                <div className="mb-8">
                  <h3 className="text-xl font-semibold mb-4">Recent Activity</h3>
                  <RecentActivity limit={5} />
                </div>
                
                <div className="mb-8">
                  <h3 className="text-xl font-semibold mb-4">Quick Actions</h3>
                  <div className="grid grid-cols-2 gap-4">
                    <button 
                      onClick={handleRefresh}
                      disabled={isLoading}
                      className="bg-blue-500 text-white px-4 py-2 rounded-lg hover:bg-blue-600 transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
                    >
                      {isLoading ? 'Refreshing...' : 'Refresh Data'}
                    </button>
                    <button 
                      onClick={() => setActiveTab('leads')}
                      className="bg-gray-500 text-white px-4 py-2 rounded-lg hover:bg-gray-600"
                    >
                      View All Leads
                    </button>
                  </div>
                </div>
              </div>
            )}

            {activeTab === 'leads' && (
              <div className="bg-white rounded-lg shadow-md p-6">
                <div className="flex justify-between items-center mb-6">
                  <h2 className="text-2xl font-bold">All Leads</h2>
                  <button 
                    onClick={handleRefresh}
                    disabled={isLoading}
                    className="bg-blue-500 text-white px-4 py-2 rounded-lg hover:bg-blue-600 transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
                  >
                    {isLoading ? 'Refreshing...' : 'Refresh Data'}
                  </button>
                </div>
                
                <div className="mb-4">
                  <div className="flex gap-4 mb-4">
                    <input
                      type="text"
                      placeholder="Search leads..."
                      value={searchQuery}
                      onChange={(e) => setSearchQuery(e.target.value)}
                      className="flex-1 px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
                    />
                    <select
                      value={statusFilter}
                      onChange={(e) => setStatusFilter(e.target.value as any)}
                      className="px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
                    >
                      <option value="all">All Status</option>
                      <option value="new">New</option>
                      <option value="dismissed">Dismissed</option>
                      <option value="actioned">Actioned</option>
                    </select>
                    <select
                      value={platformFilter}
                      onChange={(e) => setPlatformFilter(e.target.value as any)}
                      className="px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
                    >
                      <option value="all">All Platforms</option>
                      <option value="reddit">Reddit</option>
                      <option value="hackernews">Hacker News</option>
                      <option value="lobste.rs">Lobste.rs</option>
                    </select>
                  </div>
                  
                  <LeadTable
                    leads={filteredLeads}
                    onDismiss={handleDismiss}
                    onView={handleView}
                    onAction={handleAction}
                  />
                </div>
              </div>
            )}

            {activeTab === 'analytics' && (
              <div className="bg-white rounded-lg shadow-md p-6">
                <h2 className="text-2xl font-bold mb-6">Platform Analytics</h2>
                <PlatformAnalytics leads={leads} />
              </div>
            )}

            {activeTab === 'settings' && (
              <SettingsPanel />
            )}
          </div>
        </div>
      </main>

      <LeadDetailModal
        lead={selectedLead}
        open={isModalOpen}
        onOpenChange={setIsModalOpen}
        onDismiss={handleDismiss}
        onAction={handleAction}
      />
    </div>
  );
}