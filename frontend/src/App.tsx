import React, { useState, useEffect } from 'react';
import { ChevronRight, Plus, Loader2, CheckCircle, XCircle, Clock } from 'lucide-react';

// Types
interface Job {
  id: string;
  channel: string;
  content_type: string;
  target: string;
  num_posts: number;
  status: string;
  created_at: string;
  total_posts_scraped: number;
}

interface Post {
  id: string;
  text: string;
  author: string;
  likes: number;
  comments: number;
  engagement_score: number;
  sentiment: string;
  hashtags?: string[];
}

interface GeneratedContent {
  id: string;
  generated_text: string;
  tone: string;
  length: string;
  engagement_prediction: number;
  created_at: string;
}

const API_URL = import.meta.env.VITE_API_URL || '';

function App() {
  const [isAuthenticated, setIsAuthenticated] = useState(false);
  const [token, setToken] = useState<string | null>(null);
  const [activeTab, setActiveTab] = useState<'jobs' | 'posts' | 'content'>('jobs');
  const [jobs, setJobs] = useState<Job[]>([]);
  const [posts, setPosts] = useState<Post[]>([]);
  const [selectedPostIds, setSelectedPostIds] = useState<string[]>([]);
  const [generatedContent, setGeneratedContent] = useState<GeneratedContent[]>([]);
  const [loading, setLoading] = useState(false);
  const [tone, setTone] = useState('professional');
  const [length, setLength] = useState('medium');

  // Login
  const [loginEmail, setLoginEmail] = useState('');
  const [loginPassword, setLoginPassword] = useState('');

  // New Job Form
  const [channel, setChannel] = useState('Instagram');
  const [contentType, setContentType] = useState('profile');
  const [target, setTarget] = useState('');
  const [numPosts, setNumPosts] = useState(10);

  useEffect(() => {
    const savedToken = localStorage.getItem('token');
    if (savedToken) {
      setToken(savedToken);
      setIsAuthenticated(true);
      fetchJobs(savedToken);
    }
  }, []);

  const handleLogin = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);

    try {
      const response = await fetch(`${API_URL}/api/v1/auth/login`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ email: loginEmail, password: loginPassword }),
      });

      if (response.ok) {
        const data = await response.json();
        setToken(data.access_token);
        localStorage.setItem('token', data.access_token);
        setIsAuthenticated(true);
        fetchJobs(data.access_token);
      } else {
        alert('Login failed');
      }
    } catch (error) {
      alert('Login error');
    } finally {
      setLoading(false);
    }
  };

  const handleRegister = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);

    try {
      const response = await fetch(`${API_URL}/api/v1/auth/register`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ email: loginEmail, password: loginPassword }),
      });

      if (response.ok) {
        const data = await response.json();
        setToken(data.access_token);
        localStorage.setItem('token', data.access_token);
        setIsAuthenticated(true);
        fetchJobs(data.access_token);
      } else {
        alert('Registration failed');
      }
    } catch (error) {
      alert('Registration error');
    } finally {
      setLoading(false);
    }
  };

  const fetchJobs = async (authToken: string) => {
    try {
      const response = await fetch(`${API_URL}/api/v1/jobs/`, {
        headers: { Authorization: `Bearer ${authToken}` },
      });

      if (response.ok) {
        const data = await response.json();
        setJobs(data.jobs || []);
      }
    } catch (error) {
      console.error('Error fetching jobs:', error);
    }
  };

  const fetchPosts = async (jobId?: string) => {
    if (!token) return;

    try {
      const url = jobId
        ? `${API_URL}/api/v1/posts/?job_id=${jobId}`
        : `${API_URL}/api/v1/posts/`;

      const response = await fetch(url, {
        headers: { Authorization: `Bearer ${token}` },
      });

      if (response.ok) {
        const data = await response.json();
        setPosts(data.posts || []);
      }
    } catch (error) {
      console.error('Error fetching posts:', error);
    }
  };

  const fetchGeneratedContent = async () => {
    if (!token) return;
    try {
      const response = await fetch(`${API_URL}/api/v1/content/`, {
        headers: { Authorization: `Bearer ${token}` },
      });
      if (response.ok) {
        const data = await response.json();
        setGeneratedContent(data.content || []);
      }
    } catch (error) {
      console.error('Error fetching generated content:', error);
    }
  };

  const generateContent = async () => {
    if (!token || selectedPostIds.length === 0) return;
    setLoading(true);
    try {
      const response = await fetch(`${API_URL}/api/v1/content/generate`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify({
          post_ids: selectedPostIds,
          tone,
          length,
          include_hashtags: true,
          include_emojis: true,
        }),
      });
      if (!response.ok) throw new Error('Generation failed');
      const generated = await response.json();
      setGeneratedContent((current) => [generated, ...current]);
      setActiveTab('content');
    } catch (error) {
      alert('Could not generate content. Check your API configuration.');
    } finally {
      setLoading(false);
    }
  };

  const createJob = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!token) return;

    setLoading(true);

    try {
      const response = await fetch(`${API_URL}/api/v1/jobs/`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify({
          channel,
          content_type: contentType,
          target,
          num_posts: numPosts,
        }),
      });

      if (response.ok) {
        alert('Job created successfully!');
        setTarget('');
        fetchJobs(token);
      } else {
        alert('Failed to create job');
      }
    } catch (error) {
      alert('Error creating job');
    } finally {
      setLoading(false);
    }
  };

  if (!isAuthenticated) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center p-4">
        <div className="max-w-md w-full bg-white rounded-lg shadow-lg p-8">
          <h1 className="text-3xl font-bold text-center mb-6">Viral Content SaaS</h1>

          <form onSubmit={handleLogin} className="space-y-4">
            <div>
              <label className="block text-sm font-medium mb-2">Email</label>
              <input
                type="email"
                value={loginEmail}
                onChange={(e) => setLoginEmail(e.target.value)}
                className="w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-blue-500"
                required
              />
            </div>

            <div>
              <label className="block text-sm font-medium mb-2">Password</label>
              <input
                type="password"
                value={loginPassword}
                onChange={(e) => setLoginPassword(e.target.value)}
                className="w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-blue-500"
                required
              />
            </div>

            <div className="flex gap-2">
              <button
                type="submit"
                disabled={loading}
                className="flex-1 bg-blue-600 text-white py-2 rounded-lg hover:bg-blue-700 disabled:opacity-50"
              >
                {loading ? <Loader2 className="animate-spin mx-auto" /> : 'Login'}
              </button>

              <button
                type="button"
                onClick={handleRegister}
                disabled={loading}
                className="flex-1 bg-green-600 text-white py-2 rounded-lg hover:bg-green-700 disabled:opacity-50"
              >
                Register
              </button>
            </div>
          </form>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white shadow-sm">
        <div className="max-w-7xl mx-auto px-4 py-4 flex justify-between items-center">
          <h1 className="text-2xl font-bold">Viral Content SaaS</h1>
          <button
            onClick={() => {
              setIsAuthenticated(false);
              setToken(null);
              localStorage.removeItem('token');
            }}
            className="text-sm text-gray-600 hover:text-gray-900"
          >
            Logout
          </button>
        </div>
      </header>

      {/* Tabs */}
      <div className="max-w-7xl mx-auto px-4 mt-6">
        <div className="flex gap-4 border-b">
          {['jobs', 'posts', 'content'].map((tab) => (
            <button
              key={tab}
              onClick={() => {
                setActiveTab(tab as any);
                if (tab === 'posts') fetchPosts();
                if (tab === 'content') fetchGeneratedContent();
              }}
              className={`px-4 py-2 font-medium capitalize ${
                activeTab === tab
                  ? 'border-b-2 border-blue-600 text-blue-600'
                  : 'text-gray-600 hover:text-gray-900'
              }`}
            >
              {tab}
            </button>
          ))}
        </div>
      </div>

      <div className="max-w-7xl mx-auto px-4 py-6">
        {/* Jobs Tab */}
        {activeTab === 'jobs' && (
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
            {/* Create Job Form */}
            <div className="bg-white rounded-lg shadow p-6">
              <h2 className="text-xl font-bold mb-4">Create Scraping Job</h2>

              <form onSubmit={createJob} className="space-y-4">
                <div>
                  <label className="block text-sm font-medium mb-2">Channel</label>
                  <select
                    value={channel}
                    onChange={(e) => setChannel(e.target.value)}
                    className="w-full px-3 py-2 border rounded-lg"
                  >
                    <option>Instagram</option>
                    <option>Twitter</option>
                    <option>LinkedIn</option>
                  </select>
                </div>

                <div>
                  <label className="block text-sm font-medium mb-2">Content Type</label>
                  <select
                    value={contentType}
                    onChange={(e) => setContentType(e.target.value)}
                    className="w-full px-3 py-2 border rounded-lg"
                  >
                    <option value="profile">Profile</option>
                    <option value="hashtag">Hashtag</option>
                  </select>
                </div>

                <div>
                  <label className="block text-sm font-medium mb-2">
                    {contentType === 'profile' ? 'Username' : 'Hashtag'}
                  </label>
                  <input
                    type="text"
                    value={target}
                    onChange={(e) => setTarget(e.target.value)}
                    placeholder={contentType === 'profile' ? 'natgeo' : 'travel'}
                    className="w-full px-3 py-2 border rounded-lg"
                    required
                  />
                </div>

                <div>
                  <label className="block text-sm font-medium mb-2">Number of Posts</label>
                  <input
                    type="number"
                    value={numPosts}
                    onChange={(e) => setNumPosts(parseInt(e.target.value))}
                    min="1"
                    max="100"
                    className="w-full px-3 py-2 border rounded-lg"
                  />
                </div>

                <button
                  type="submit"
                  disabled={loading}
                  className="w-full bg-blue-600 text-white py-2 rounded-lg hover:bg-blue-700 disabled:opacity-50 flex items-center justify-center gap-2"
                >
                  {loading ? (
                    <Loader2 className="animate-spin" size={20} />
                  ) : (
                    <>
                      <Plus size={20} />
                      Start Scraping
                    </>
                  )}
                </button>
              </form>
            </div>

            {/* Jobs List */}
            <div className="lg:col-span-2 bg-white rounded-lg shadow p-6">
              <h2 className="text-xl font-bold mb-4">Scraping Jobs</h2>

              <div className="space-y-3">
                {jobs.map((job) => (
                  <div
                    key={job.id}
                    className="p-4 border rounded-lg hover:shadow-md transition-shadow cursor-pointer"
                    onClick={() => fetchPosts(job.id)}
                  >
                    <div className="flex items-center justify-between">
                      <div>
                        <div className="font-medium">
                          {job.channel} • {job.content_type}
                        </div>
                        <div className="text-sm text-gray-600">
                          Target: {job.target} • Posts: {job.num_posts}
                        </div>
                        <div className="text-xs text-gray-500 mt-1">
                          {new Date(job.created_at).toLocaleString()}
                        </div>
                      </div>

                      <div className="flex items-center gap-2">
                        <StatusBadge status={job.status} />
                        <ChevronRight size={20} className="text-gray-400" />
                      </div>
                    </div>
                  </div>
                ))}

                {jobs.length === 0 && (
                  <div className="text-center py-8 text-gray-500">No jobs yet</div>
                )}
              </div>
            </div>
          </div>
        )}

        {/* Posts Tab */}
        {activeTab === 'posts' && (
          <div className="bg-white rounded-lg shadow p-6">
            <h2 className="text-xl font-bold mb-4">Scraped Posts</h2>

            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
              {posts.map((post) => (
                <div key={post.id} className="p-4 border rounded-lg">
                  <div className="flex items-center justify-between mb-2">
                    <label className="flex items-center gap-2 font-medium text-sm">
                      <input
                        type="checkbox"
                        checked={selectedPostIds.includes(post.id)}
                        onChange={() => setSelectedPostIds((current) =>
                          current.includes(post.id)
                            ? current.filter((id) => id !== post.id)
                            : [...current, post.id]
                        )}
                      />
                      @{post.author}
                    </label>
                    <SentimentBadge sentiment={post.sentiment} />
                  </div>

                  <p className="text-sm text-gray-700 mb-3 line-clamp-3">{post.text}</p>

                  <div className="flex items-center gap-4 text-xs text-gray-600">
                    <span>❤️ {post.likes}</span>
                    <span>💬 {post.comments}</span>
                    <span>📊 {post.engagement_score}</span>
                  </div>
                </div>
              ))}

              {posts.length === 0 && (
                <div className="col-span-full text-center py-8 text-gray-500">
                  No posts yet. Create a scraping job to get started!
                </div>
              )}
            </div>

            <div className="mt-6 flex flex-wrap items-center gap-3 border-t pt-4">
              <select value={tone} onChange={(e) => setTone(e.target.value)} className="px-3 py-2 border rounded-lg">
                <option value="professional">Professional</option>
                <option value="casual">Casual</option>
                <option value="funny">Funny</option>
                <option value="inspiring">Inspiring</option>
              </select>
              <select value={length} onChange={(e) => setLength(e.target.value)} className="px-3 py-2 border rounded-lg">
                <option value="short">Short</option>
                <option value="medium">Medium</option>
                <option value="long">Long</option>
              </select>
              <button
                type="button"
                onClick={generateContent}
                disabled={loading || selectedPostIds.length === 0}
                className="bg-blue-600 text-white px-4 py-2 rounded-lg disabled:opacity-50"
              >
                {loading ? 'Generating...' : `Generate from ${selectedPostIds.length} post${selectedPostIds.length === 1 ? '' : 's'}`}
              </button>
            </div>
          </div>
        )}

        {/* Content Generation Tab */}
        {activeTab === 'content' && (
          <div className="bg-white rounded-lg shadow p-6">
            <h2 className="text-xl font-bold mb-4">AI Content Generation</h2>
            {generatedContent.length === 0 ? (
              <div className="text-center py-8 text-gray-500">
                Select posts from the Posts tab to generate viral content
              </div>
            ) : (
              <div className="space-y-4">
                {generatedContent.map((content) => (
                  <article key={content.id} className="border rounded-lg p-4">
                    <p className="text-gray-800 whitespace-pre-wrap">{content.generated_text}</p>
                    <div className="mt-3 text-xs text-gray-500 flex gap-4">
                      <span>{content.tone}</span>
                      <span>{content.length}</span>
                      <span>Predicted engagement: {content.engagement_prediction}</span>
                    </div>
                  </article>
                ))}
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
}

// Helper Components
const StatusBadge = ({ status }: { status: string }) => {
  const config = {
    pending: { icon: Clock, color: 'text-yellow-600 bg-yellow-100' },
    running: { icon: Loader2, color: 'text-blue-600 bg-blue-100' },
    completed: { icon: CheckCircle, color: 'text-green-600 bg-green-100' },
    failed: { icon: XCircle, color: 'text-red-600 bg-red-100' },
    cancelled: { icon: XCircle, color: 'text-gray-600 bg-gray-100' },
  };

  const { icon: Icon, color } = config[status as keyof typeof config] || config.pending;

  return (
    <span className={`px-2 py-1 rounded-full text-xs font-medium ${color} flex items-center gap-1`}>
      <Icon size={14} className={status === 'running' ? 'animate-spin' : ''} />
      {status}
    </span>
  );
};

const SentimentBadge = ({ sentiment }: { sentiment: string }) => {
  const colors = {
    positive: 'text-green-600 bg-green-100',
    negative: 'text-red-600 bg-red-100',
    neutral: 'text-gray-600 bg-gray-100',
  };

  return (
    <span className={`px-2 py-1 rounded-full text-xs font-medium ${colors[sentiment as keyof typeof colors] || colors.neutral}`}>
      {sentiment}
    </span>
  );
};

export default App;
