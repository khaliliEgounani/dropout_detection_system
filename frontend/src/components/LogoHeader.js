import React from 'react';

const LogoHeader = ({ size = "large", showSlogan = true, showMinistry = true }) => {
  const getSizeClasses = () => {
    switch (size) {
      case "small":
        return {
          container: "flex items-center space-x-3",
          logo: "h-8 w-auto",
          ministryLogo: "h-6 w-auto",
          title: "text-lg font-bold",
          slogan: "text-xs",
          ministryText: "text-xs"
        };
      case "medium":
        return {
          container: "flex items-center space-x-4",
          logo: "h-12 w-auto",
          ministryLogo: "h-8 w-auto",
          title: "text-xl font-bold",
          slogan: "text-sm",
          ministryText: "text-xs"
        };
      case "large":
      default:
        return {
          container: "flex items-center space-x-6",
          logo: "h-16 w-auto",
          ministryLogo: "h-12 w-auto",
          title: "text-2xl font-bold",
          slogan: "text-base",
          ministryText: "text-sm"
        };
    }
  };

  const classes = getSizeClasses();

  return (
    <div className="flex items-center justify-between w-full">
      {/* Section gauche - Logo Najah et informations */}
      <div className={classes.container}>
        <img
          src="/images/najah-logo.png"
          alt="Logo Najah"
          className={classes.logo}
        />
        <div className="text-center">
          <h1 className={`${classes.title} text-white mb-1`}>
            Système de Détection du Décrochage
          </h1>
          {showSlogan && (
            <p className={`${classes.slogan} text-blue-200 italic`}>
              "Suivre pour prévenir, accompagner pour réussir"
            </p>
          )}
        </div>
      </div>

      {/* Section droite - Logo Ministère */}
      {showMinistry && (
        <div className="flex items-center space-x-3">
          <div className="text-right">
            <p className={`${classes.ministryText} text-white font-medium`}>
              Ministère de l'Éducation
            </p>
            <p className={`${classes.ministryText} text-blue-200`}>
              Maroc
            </p>
          </div>
          <img
            src="/images/ministere-education.png"
            alt="Logo Ministère de l'Éducation"
            className={classes.ministryLogo}
          />
        </div>
      )}
    </div>
  );
};

export default LogoHeader;
