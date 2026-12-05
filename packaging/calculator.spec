Name:           calculator
Version:        1.0
Release:        1%{?dist}
Summary:        Calculator with scientific functions, memory and history
Summary(ru):    Калькулятор с научными функциями, памятью и историей

License:        MIT
BuildArch:      x86_64
Source0:        calculator

%description
GUI calculator: arithmetic, scientific functions (sin, cos, power, sqrt,
floor, ceil), memory (m+, m-, mc, mr) and expression history.

%description -l ru
Графический калькулятор: арифметика, научные функции (sin, cos, степень,
корень, floor, ceil), работа с памятью (m+, m-, mc, mr) и история вычислений.

%install
mkdir -p %{buildroot}/usr/bin
install -m 755 %{_sourcedir}/calculator %{buildroot}/usr/bin/calculator

%files
/usr/bin/calculator

%changelog
* Fri Dec 05 2026 KB-3 student group - 1.0-1
- First build
