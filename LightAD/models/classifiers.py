import time
from sklearn import tree
from sklearn.neighbors import KNeighborsClassifier
from sklearn.neural_network import MLPClassifier

def decision_tree(train_data, testing_data, train_labels, **params_dict):

	start_time = time.time()
	
	#training
	clf = tree.DecisionTreeClassifier(**params_dict)
	clf = clf.fit(train_data, train_labels)

	end_time = time.time()
	train_time = end_time-start_time

	start_time = time.time()
	prediction = list(clf.predict(testing_data))
	end_time = time.time()
	infer_time = end_time-start_time

	return prediction, train_time, infer_time

def KNN(train_data, testing_data, train_labels, **params_dict):

	def drop_duplicate(data, labels):
		# Fix: Use numpy operations for array comparison
		import numpy as np
		data_array = np.array(data)
		unique_data, unique_indices = np.unique(data_array, axis=0, return_index=True)
		unique_labels = labels[unique_indices]
		return unique_data, unique_labels
	
	start_time = time.time()
	train_data, train_labels_new = drop_duplicate(train_data, train_labels)

	#training
	clf = KNeighborsClassifier(**params_dict)
	clf.fit(train_data, train_labels_new)

	end_time = time.time()
	train_time = end_time-start_time

	start_time = time.time()
	# Fix: Use numpy operations for caching predictions
	prediction = []
	pre_dict = {}
	for idx, x in enumerate(testing_data):
		x_key = x.tobytes() if hasattr(x, 'tobytes') else str(x)
		if x_key not in pre_dict:
			temp_prediction = clf.predict([x])[0]
			pre_dict[x_key] = temp_prediction
			prediction.append(temp_prediction)
		else:
			prediction.append(pre_dict[x_key])
	end_time = time.time()
	infer_time = end_time-start_time	
	return prediction, train_time, infer_time

def MLP(train_data, testing_data, train_labels, **params_dict):
	start_time = time.time()
	
	#training
	clf = MLPClassifier(**params_dict)
	clf.fit(train_data, train_labels)

	end_time = time.time()
	train_time = end_time-start_time

	start_time = time.time()
	prediction = clf.predict(testing_data)
	end_time = time.time()
	infer_time = end_time-start_time
	return prediction, train_time, infer_time
