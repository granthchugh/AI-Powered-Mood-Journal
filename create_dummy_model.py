import pickle 
from sklearn.dummy import DummyClassifier
#Creaing a dummy model that always predicts "Happy"
dummy_model=dummyClassifier(stratedy="most_happy")
dummy_model.fit([[0],[1],[2]], ["Happy","Sad","Neutral"])

#Save it as emotion_model.pkl
with open("emotion_model.pkl", "wb") as f:
    pickle.dump(dummy_model, f)

print("Dummy emotion_model.pkl created successfully!")
