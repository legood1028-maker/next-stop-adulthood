PROFILES = {
 'Career Trailblazer': ('salary growth finance transport education', 'Build momentum in your career.', 'Regional pay, employment growth and business availability'),
 'Financial Freedom Seeker': ('rent home', 'Make room in your budget for the future.', 'Housing costs'),
 'Weekend Socialite': ('bars dining arts retail cinema young', 'Find a place with plenty to explore after work.', 'Business density and young adult population'),
 'Outdoor Explorer': ('climate fitness golf', 'Make your free time an adventure.', 'Temperature preferences and recreation establishments'),
 'Everyday Cruiser': ('commute transit drive', 'Make everyday routines easier.', 'Commute duration and commuting patterns'),
 'Homeward Bound': ('distance', 'Keep your favorite people within reach.', 'Straight-line distance to your chosen county'),
}
def lifestyle(weights):
 scores={name:sum(weights.get(k,0) for k in keys.split()) for name,(keys,_,_) in PROFILES.items()}
 high=max(scores.values(),default=0); leaders=[n for n,v in scores.items() if v==high]
 if high==0 or len(leaders)>1: return 'Balanced Adventurer','You value a mix of priorities.','No single category dominates your selected weights.',scores
 name=leaders[0]; return name,PROFILES[name][1],PROFILES[name][2],scores
