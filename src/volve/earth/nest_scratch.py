#%%
# Create a lambda object called with underscore _
# Used for creating small anonymous functions
# And shortening pandas code in self-referential situations
# EXAMPLES
# df[df['sex'] == 'M' & df['age'] > 30] becomes
# df[_['sex'] == 'M' & _['age'] > 30]
# Let's imagine we have a JSON object resembling
import json
import os
from trees import *
from volve.earth.nest import Indexer, IndexPath, MultiDimensional, _
#%%
_['event', 0, 'script', 'id']  # Returns an IndexPath Object
_['request', 'auth', 'basic', :, 'value']  # Supports Slices
# Consider creating variable width repeated underscores (of _{3,} length)
# Which create try-except blocks or something like that
        
E = MultiDimensional(events)
E['item', :, 'method']
E['item', :, 'method', :, 'request', 'auth', _['value'] == 50]
#%%
G = MultiDimensional(grades)
scores = G[:, 'score']
      
#%%
X = MultiDimensional([
    [[1, 2, 3], [4, 5, 6], [7, 8, 9]],
    [[10, 11, 12], [13, 14, 15], [16, 17, 18]],
    [[19, 20, 21], [22, 23, 24], [25, 26, 27]] 
])
print(X[:, :, 2])
J = MultiDimensional(space_services)
# J['item',0:,'item',0,'request','method']
# J['item',0:,'item',0,'request','method']
# J['item',0:,'item',0,'request'] 
# J['item',2:]
J['item',0,'item',0:,['name',('event',0,'script','id'),('request','auth','basic',[0,1],'value')]]
#%%
#J['item',0,'item',:,['name',_['event',0,'script','id'],_['request','auth','basic',:,'value']]]
id = _['event',0,'script','id']
creds = _['request','auth','basic',:,'value']
J['item',:,'item',:,_['name',id,creds]]
# J['item',:,'item',:,['name',]]
#%%
# TODO: Indexers should be able to store indexers inside (recursively)
# Now I want to retrieve the same data, but transform it into a different structure
# I want to create a mapping of event IDs to their corresponding credentials
event_creds_map = {id: creds}
# I want to create a list of dictionaries, each containing the name, event ID, and credentials
event_creds_list = [{'name': _['name'], 'event_id': id, 'credentials': creds}]
# What should a dict be used for in indexing?
#%%
# Ponder What Else We Could be Using the _ for
# Filtering:  J[_['col'] > 5]
# Maps:       J[_['col'] * 2]
# Conditions: J[{_['col'] < 0: -_['col']}]
# Reductions: (_+_)
# _(str) creates a regex matching object
# Custom Filtering logic, per dimension
J['item', :, _['name'] == 'Authorization']
# Alternative
# J['item', :, {'score': _<5}]
# This is inferior because we can't join with ORs
# _: as general (else clause)
# If no else clause, return data as is
# PROBLEM: We need to verify on an index
# AND index further in the same line
# J[
#     'item', 
#         :, 
#             {_['name'] == 'Authorization': 
#                     _['item',
#                         :,
#                             [
#                                 'name',_['event',0,'script','id'],_['request','auth','basic',:,'value']
#                 ]
#             ]
#         }
# ]
#%%
id = _['event',0,'script','id']
creds = _['request','auth','basic',:,'value']
J['item', :, {_['name'] == 'Authorization': _['item',:,['name',id,creds]]}]
#%%
J = MultiDimensional(space_services)
# J['item',0:,'item',0,'request','method']
# J['item',0:,'item',0,'request','method']
# J['item',0:,'item',0,'request'] 
# J['item',2:]
J['item',0,'item',0:,['name',('event',0,'script','id'),('request','auth','basic',[0,1],'value')]]
J[('item',0)] == J['item',0]
#%%
# Store the coordinates as _['item',0,'item',0:,['name',('event',0,'script','id'),'request']]
J['item',0,'item',:,['name',_['event',0,'script','id'],_['request','auth','basic',:,'value']]]
id = _['event',0,'script','id']
creds = _['request','auth','basic',:,'value']
J['item',0,'item',:,['name',id,creds]]
