import React from 'react';
import { useNavigate } from 'react-router-dom';

const LandingPage = () => {
    const navigate = useNavigate();

    const handleAccessPlatform = () => {
        navigate('/auth');
    };

    return (
        <div className="bg-gray-50" dir="rtl">
            {/* Header */}
            <header className="bg-white shadow-md py-4">
                <div className="container mx-auto px-4 flex justify-between items-center">
                    {/* Ministère de l'Éducation Logo */}
                    <div className="w-24">
                        <img
                            src="/images/ministere-education.png"
                            alt="Logo Ministère de l'Éducation Nationale Maroc"
                            className="w-full h-auto"
                        />
                    </div>
                    
                    {/* Platform Name */}
                    <div className="text-center">
                        <h1 className="text-lg md:text-xl font-bold text-gray-800">Système de Détection Précoce de l'Abandon Scolaire</h1>
                    </div>
                    
                    {/* Platform Logo */}
                    <div className="w-24">
                        <img
                            src="/images/najah-logo.png"
                            alt="Logo EduTrack"
                            className="w-full h-auto"
                        />
                    </div>
                </div>
            </header>

            {/* Hero Section */}
            <section className="bg-gradient-to-r from-blue-900 to-green-800 text-white py-16 md:py-24">
                <div className="container mx-auto px-4 text-center">
                    <h1 className="text-3xl md:text-5xl font-bold mb-4">EduTrack | <span className="text-yellow-300">مسار النجاح</span></h1>
                    <p className="text-xl md:text-2xl mb-8">"Suivre pour prévenir, accompagner pour réussir"</p>
                    <button
                        onClick={handleAccessPlatform}
                        className="bg-yellow-400 hover:bg-yellow-500 text-gray-900 font-bold py-3 px-8 rounded-full text-lg transition duration-300 transform hover:scale-105"
                    >
                        Accéder à la plateforme
                    </button>
                </div>
            </section>

            {/* Features Section */}
            <section className="py-16 bg-white">
                <div className="container mx-auto px-4">
                    <h2 className="text-3xl font-bold text-center text-gray-800 mb-12">Nos Missions</h2>
                    
                    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-8">
                        {/* Feature 1 */}
                        <div className="bg-white rounded-lg shadow-md p-6 border-l-4 border-blue-600 transition duration-300 hover:transform hover:translate-y-[-5px] hover:shadow-lg">
                            <div className="text-blue-600 mb-4">
                                <svg xmlns="http://www.w3.org/2000/svg" className="h-12 w-12" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2" />
                                </svg>
                            </div>
                            <h3 className="text-xl font-bold text-gray-800 mb-3">Suivi des élèves</h3>
                            <p className="text-gray-600">Surveillance continue des indicateurs de performance et d'assiduité des élèves pour identifier les signes précurseurs de décrochage.</p>
                        </div>
                        
                        {/* Feature 2 */}
                        <div className="bg-white rounded-lg shadow-md p-6 border-l-4 border-green-600 transition duration-300 hover:transform hover:translate-y-[-5px] hover:shadow-lg">
                            <div className="text-green-600 mb-4">
                                <svg xmlns="http://www.w3.org/2000/svg" className="h-12 w-12" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M13 7h8m0 0v8m0-8l-8 8-4-4-6 6" />
                                </svg>
                            </div>
                            <h3 className="text-xl font-bold text-gray-800 mb-3">Détection précoce</h3>
                            <p className="text-gray-600">Algorithmes avancés pour détecter les risques d'abandon scolaire avant qu'ils ne deviennent critiques.</p>
                        </div>
                        
                        {/* Feature 3 */}
                        <div className="bg-white rounded-lg shadow-md p-6 border-l-4 border-orange-500 transition duration-300 hover:transform hover:translate-y-[-5px] hover:shadow-lg">
                            <div className="text-orange-500 mb-4">
                                <svg xmlns="http://www.w3.org/2000/svg" className="h-12 w-12" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M12 6.253v13m0-13C10.832 5.477 9.246 5 7.5 5S4.168 5.477 3 6.253v13C4.168 18.477 5.754 18 7.5 18s3.332.477 4.5 1.253m0-13C13.168 5.477 14.754 5 16.5 5c1.747 0 3.332.477 4.5 1.253v13C19.832 18.477 18.247 18 16.5 18c-1.746 0-3.332.477-4.5 1.253" />
                                </svg>
                            </div>
                            <h3 className="text-xl font-bold text-gray-800 mb-3">Accompagnement</h3>
                            <p className="text-gray-600">Programmes personnalisés pour soutenir les élèves à risque avec des solutions adaptées à leurs besoins spécifiques.</p>
                        </div>
                        
                        {/* Feature 4 */}
                        <div className="bg-white rounded-lg shadow-md p-6 border-l-4 border-yellow-500 transition duration-300 hover:transform hover:translate-y-[-5px] hover:shadow-lg">
                            <div className="text-yellow-500 mb-4">
                                <svg xmlns="http://www.w3.org/2000/svg" className="h-12 w-12" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M9 12l2 2 4-4m5.618-4.016A11.955 11.955 0 0112 2.944a11.955 11.955 0 01-8.618 3.04A12.02 12.02 0 003 9c0 5.591 3.824 10.29 9 11.622 5.176-1.332 9-6.03 9-11.622 0-1.042-.133-2.052-.382-3.016z" />
                                </svg>
                            </div>
                            <h3 className="text-xl font-bold text-gray-800 mb-3">Aide à la réussite</h3>
                            <p className="text-gray-600">Ressources et outils pédagogiques pour renforcer les compétences des élèves et favoriser leur réussite scolaire.</p>
                        </div>
                    </div>
                </div>
            </section>

            {/* Stats Section */}
            <section className="py-16 bg-gray-100">
                <div className="container mx-auto px-4">
                    <div className="grid grid-cols-1 md:grid-cols-3 gap-8 text-center">
                        <div className="bg-white p-6 rounded-lg shadow-sm">
                            <div className="text-4xl font-bold text-blue-600 mb-2">95%</div>
                            <div className="text-gray-600">Des établissements couverts</div>
                        </div>
                        <div className="bg-white p-6 rounded-lg shadow-sm">
                            <div className="text-4xl font-bold text-green-600 mb-2">78%</div>
                            <div className="text-gray-600">Réduction du décrochage</div>
                        </div>
                        <div className="bg-white p-6 rounded-lg shadow-sm">
                            <div className="text-4xl font-bold text-yellow-500 mb-2">10K+</div>
                            <div className="text-gray-600">Élèves accompagnés</div>
                        </div>
                    </div>
                </div>
            </section>

            {/* Footer */}
            <footer className="bg-gray-800 text-white py-8">
                <div className="container mx-auto px-4">
                    <div className="flex flex-col md:flex-row justify-between items-center">
                        <div className="mb-4 md:mb-0">
                            <p className="text-sm">© Ministère de l'Éducation Nationale – Royaume du Maroc</p>
                        </div>
                        <div className="flex space-x-6">
                            <a href="#" className="hover:text-yellow-400 transition">Contact</a>
                            <a href="#" className="hover:text-yellow-400 transition">Mentions légales</a>
                            <a href="#" className="hover:text-yellow-400 transition">Accessibilité</a>
                        </div>
                    </div>
                    <div className="mt-6 pt-6 border-t border-gray-700 text-center text-sm text-gray-400">
                        <p>EduTrack - Système de Détection Précoce de l'Abandon Scolaire</p>
                        <p className="mt-2">"Suivre pour prévenir, accompagner pour réussir"</p>
                    </div>
                </div>
            </footer>
        </div>
    );
};

export default LandingPage;