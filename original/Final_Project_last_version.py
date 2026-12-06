#EM-624
#Final Project

#Elia Rezaeian
#Importing Required Library
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns


#Read All Datasets
pop_df = pd.read_csv('2021 US Census Data.csv')
IOU_df = pd.read_csv('US Electric Company Rates IOU 2020.csv')
Non_IOU_df = pd.read_csv('US Electric Company Rates non-IOU 2020.csv')
ghgp_df = pd.read_csv('GHGP.csv')
Emission_df = pd.read_csv('Emissions_by_fueltype.csv')
Fuel_Type = pd.read_csv('Fuel_Type.csv')


# Preprocessing

# Remove whitespace from column names
pop_df.columns = pop_df.columns.str.strip().str.replace(' ', '_')
IOU_df.columns = IOU_df.columns.str.strip().str.replace(' ', '_')
Non_IOU_df.columns = Non_IOU_df.columns.str.strip().str.replace(' ', '_')
ghgp_df.columns = ghgp_df.columns.str.strip().str.replace(' ', '_')
Emission_df.columns = Emission_df.columns.str.strip().str.replace(' ', '_')
Fuel_Type.columns = Fuel_Type.columns.str.strip().str.replace(' ', '_')

# Rename state column in all dataframes to "State"
pop_df.rename(columns={'state': 'State'}, inplace=True)
IOU_df.rename(columns={'state': 'State'}, inplace=True)
Non_IOU_df.rename(columns={'state': 'State'}, inplace=True)
Fuel_Type.rename(columns={'State': 'State'}, inplace=True)


#creating a dataframe having state names and their abrivations
StateData = {'state': ['Alabama', 'Alaska', 'Arizona', 'Arkansas', 'California', 'Colorado', 'Connecticut', 'Delaware', 'Florida', 'Georgia', 'Hawaii', 'Idaho', 'Illinois', 'Indiana', 'Iowa', 'Kansas', 'Kentucky', 'Louisiana', 'Maine', 'Maryland', 'Massachusetts', 'Michigan', 'Minnesota', 'Mississippi', 'Missouri', 'Montana', 'Nebraska', 'Nevada', 'New Hampshire', 'New Jersey', 'New Mexico', 'New York', 'North Carolina', 'North Dakota', 'Ohio', 'Oklahoma', 'Oregon', 'Pennsylvania', 'Rhode Island', 'South Carolina', 'South Dakota', 'Tennessee', 'Texas', 'Utah', 'Vermont', 'Virginia', 'Washington', 'West Virginia', 'Wisconsin', 'Wyoming','District of Columbia'],
        'State': ['AL', 'AK', 'AZ', 'AR', 'CA', 'CO', 'CT', 'DE', 'FL', 'GA', 'HI', 'ID', 'IL', 'IN', 'IA', 'KS', 'KY', 'LA', 'ME', 'MD', 'MA', 'MI', 'MN', 'MS', 'MO', 'MT', 'NE', 'NV', 'NH', 'NJ', 'NM', 'NY', 'NC', 'ND', 'OH', 'OK', 'OR', 'PA', 'RI', 'SC', 'SD', 'TN', 'TX', 'UT', 'VT', 'VA', 'WA', 'WV', 'WI', 'WY','DOC']}
StateData = pd.DataFrame(StateData)

#Population data
pop_df = pop_df[pop_df['COUNTY'] == 0]
pop_df = pop_df.loc[:, ('REGION','DIVISION','STNAME','POPESTIMATE2021')]
pop_df = pd.merge(StateData,pop_df, left_on = 'state', right_on= 'STNAME', how= 'outer')
pop_df = pop_df.drop(columns= [ 'state', 'STNAME'])



#Electrical Rate in the USA

# Rename columns for better readability
IOU_df.rename(columns={'comm_rate': 'IOU_comm_rate', 'ind_rate': 'IOU_ind_rate', 'res_rate': 'IOU_res_rate'}, inplace=True)
Non_IOU_df.rename(columns={'comm_rate': 'Non_IOU_comm_rate', 'ind_rate': 'Non_IOU_ind_rate', 'res_rate': 'Non_IOU_res_rate'}, inplace=True)
#IOU data
IOU_df = IOU_df.groupby(['State']).agg({'IOU_comm_rate': 'mean', 'IOU_ind_rate': 'mean', 'IOU_res_rate': 'mean'}).reset_index()
#Non-IOU data
Non_IOU_df = Non_IOU_df.groupby(['State']).agg({'Non_IOU_comm_rate': 'mean', 'Non_IOU_ind_rate': 'mean', 'Non_IOU_res_rate': 'mean'}).reset_index()
# Combine IOU_df and Non_IOU_df into a single dataframe
rates_df = pd.merge(IOU_df, Non_IOU_df, on='State', how='outer')

# Calculate the average rates for each rate type (commercial, industrial, and residential)
rates_df['Avg_comm_rate'] = (rates_df['IOU_comm_rate'] + rates_df['Non_IOU_comm_rate']) / 2
rates_df['Avg_ind_rate'] = (rates_df['IOU_ind_rate'] + rates_df['Non_IOU_ind_rate']) / 2
rates_df['Avg_res_rate'] = (rates_df['IOU_res_rate'] + rates_df['Non_IOU_res_rate']) / 2



#GHGP Data

# Fill the missing values using the previous data
ghgp_df['2021_Total_reported_direct_emissions'] = ghgp_df.apply(lambda x: x.fillna(method='bfill'), axis=1)['2021_Total_reported_direct_emissions']
# Select the relevant columns
ghgp_df = ghgp_df.loc[:, ('Facility_Id', 'State', 'Latest_Reported_Industry_Type_(sectors)', '2021_Total_reported_direct_emissions')]
# Group by State and aggregate the total reported direct emissions and count of Facility Id
ghgp_State = ghgp_df.groupby('State').agg({
    'Latest_Reported_Industry_Type_(sectors)': lambda x: x.mode().iloc[0],
    '2021_Total_reported_direct_emissions': 'sum',
    'Facility_Id': 'count'
}).reset_index()



#Emission By Fuel Type

emission_df = Emission_df.groupby(['Facility_Id','State', 'Industry_Type_(sectors)', 'Unit_Type','Unit_Name','Reporting_Year']).agg({
    'Unit_CO2_emissions_(non-biogenic)': 'sum'
}).reset_index()

pd.set_option('display.max_columns', None)
pd.set_option('display.max_rows', 100)

print(emission_df)


emission_df= pd.merge(emission_df, Fuel_Type, on=['Facility_Id', 'Unit_Name', 'State', 'Reporting_Year','Industry_Type_(sectors)'])
# Select the relevant columns
emission_df = emission_df.loc[:,('Facility_Id','State', 'Industry_Type_(sectors)','General_Fuel_Type','Unit_Type','Unit_CO2_emissions_(non-biogenic)','Reporting_Year')]


# Group by State and aggregate the total reported Unit_CO2_emissions_(non-biogenic) and most popular Fuel And Unit
emission_State = emission_df.groupby('State').agg({
    'General_Fuel_Type': lambda x: x.mode().iloc[0],
    'Unit_Type': lambda x: x.mode().iloc[0],
    'Unit_CO2_emissions_(non-biogenic)': 'sum'
}).reset_index()

# Group by Year and aggregate the total reported Unit_CO2_emissions_(non-biogenic)
emission_year = emission_df.groupby('Reporting_Year').agg({'Unit_CO2_emissions_(non-biogenic)': 'sum'}).reset_index()

# Group by fuel type and aggregate the total reported Unit_CO2_emissions_(non-biogenic)
emission_fuel_type = emission_df.groupby('General_Fuel_Type').agg({'Unit_CO2_emissions_(non-biogenic)': 'sum','State': 'count'}).reset_index()
emission_fuel_type['emission_per_facility'] = emission_fuel_type['Unit_CO2_emissions_(non-biogenic)'] / emission_fuel_type['State']
print(emission_fuel_type)
# Group by unit type and aggregate the total reported Unit_CO2_emissions_(non-biogenic)
emission_Unit_type = emission_df.groupby('Unit_Type').agg({'General_Fuel_Type': lambda x: x.mode().iloc[0],
                                                           'Unit_CO2_emissions_(non-biogenic)': 'sum',
                                                           'State': 'count'}).reset_index()
print(emission_Unit_type)
emission_Unit_type['emission_per_unit'] = emission_Unit_type['Unit_CO2_emissions_(non-biogenic)'] / emission_Unit_type['State']
print(emission_Unit_type.sort_values(by = 'emission_per_unit', ascending= False).head())



# Merge Datasets


# Merge Datasets Based on State
state_df = pd.merge(pop_df, rates_df, on = 'State')
state_df = pd.merge(state_df, ghgp_State, on = 'State')
state_df = pd.merge(state_df, emission_State, on = 'State')
state_df = state_df.sort_values(by= '2021_Total_reported_direct_emissions')

print(state_df)
#Analysis


# Group the data by region and division and calculate the sum of POPESTIMATE2021
pivoted_data = pop_df.pivot_table(index='REGION', columns='DIVISION', values='POPESTIMATE2021', aggfunc='sum')
# Create grouped bar chart
pivoted_data.plot(kind='bar', stacked=True)
# Add axis labels and title
plt.xlabel('Region')
plt.ylabel('Population')
plt.title('Population by Division and Region')
plt.show()


# Group the data by region and division and calculate the sum of Number of Facilities
pivoted_data = state_df.pivot_table(index='REGION', columns='DIVISION', values='Facility_Id', aggfunc='sum')
# Create grouped bar chart
pivoted_data.plot(kind='bar', stacked=True)
# Add axis labels and title
plt.xlabel('Region')
plt.ylabel('Number of Facilities')
plt.title('Facilities by Division and Region')
plt.show()

# Group the data by region and division and calculate the sum of Total Emission
pivoted_data = state_df.pivot_table(index='REGION', columns='DIVISION', values='2021_Total_reported_direct_emissions', aggfunc='sum')
# Create grouped bar chart
pivoted_data.plot(kind='bar', stacked=True)
# Add axis labels and title
plt.xlabel('Region')
plt.ylabel('Total Direct Emission')
plt.title('Total Direct Emission by Division and Region')
plt.show()


# Set plot size
plt.figure(figsize=(12, 8))
# Create horizontal bar chart
plt.barh(emission_fuel_type['General_Fuel_Type'], emission_fuel_type['emission_per_facility'])
# Set chart title and axis labels
plt.title('Average CO2 Emissions by Fuel Type')
plt.xlabel('Average Emissions (metric tons)')
# Show plot
plt.show()

# Set plot size
plt.figure(figsize=(12, 15))
# Create horizontal bar chart
plt.barh(state_df['State'], state_df['2021_Total_reported_direct_emissions'])
# Set chart title and axis labels
plt.title('Direct Emission per State')
plt.xlabel('Direct Emissions (metric tons)')
# Show plot
plt.show()

# Create a line chart with emissions over time
fig, ax = plt.subplots(figsize=(10, 10))
ax.plot(emission_year['Reporting_Year'], emission_year['Unit_CO2_emissions_(non-biogenic)'])
# Set axis labels and title
ax.set_xlabel('Year')
ax.set_ylabel('Emissions')
ax.set_title('Emissions Over Time')
# Show the plot
plt.show()


# compute the correlation matrix

corr_matrix = state_df[['POPESTIMATE2021','Facility_Id', 'Avg_comm_rate', 'Avg_ind_rate', 'Avg_res_rate','2021_Total_reported_direct_emissions','Unit_CO2_emissions_(non-biogenic)']].corr()
# plot the correlation matrix as a heatmap
plt.figure(figsize=(15, 15)) # set the size of the figure
sns.heatmap(corr_matrix, cmap='coolwarm')
plt.show()
# Find the state that use renewable fuel
renewable_fuel = emission_df[emission_df['General_Fuel_Type'].isin(['Biomass', 'Solid Byproducts'])]
print(renewable_fuel)

# Main Fuel used in US states
main_type_state = emission_df.groupby('State')['General_Fuel_Type'].apply(lambda x: x.mode().iloc[0])
print(main_type_state)