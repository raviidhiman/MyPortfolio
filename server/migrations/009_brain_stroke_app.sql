-- Brain Stroke Risk Prediction: link the live Stroke Risk Lab app and its GitHub repo, add the project screenshots.
-- The published paper already has its own research row, so it is not duplicated on the project item.
update items set
  live_url = 'https://stroke-app-ov0i.onrender.com/',
  repo_url = 'https://github.com/raviidhiman/stroke-app',
  project_type = 'website',
  status = 'live',
  category = 'Machine learning research',
  tech = 'Python, Flask, Gunicorn, Scikit-learn, Pandas, Logistic Regression, Random Forest, SVM',
  images = '["/assets/projects/brain-stroke-risk.jpg","/assets/projects/brain-stroke-check.jpg"]',
  preview_image = '/assets/projects/brain-stroke-risk.jpg'
where title = 'Brain Stroke Risk Prediction';

-- the paper stays with its own research row
update items set doc_url = '' where title = 'Brain Stroke Risk Prediction';
